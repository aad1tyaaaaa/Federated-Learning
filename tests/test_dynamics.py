"""Phase 5: system dynamicity. SAFA and ADD by hand, the strategy-judged re-send of a
cancelled task's update, client preemption, and in-process outages over TCP.

Hand-computed checks use the real Server with a fake transport (tests/test_server.py);
end-to-end runs use real TCP with the blackhole proxy of tests/test_e2e.py.
"""
import asyncio
import tempfile
import threading
import unittest

import numpy as np
import torch

from fl import protocol as P
from fl.client import run_client
from fl.server import Server, serve_tcp
from fl.strategies import build_strategy
from fl.strategies.add import add_deadline
from fl.strategies.fedavg import weighted_average
from fl.strategies.fedbuff import staleness_scale
from fl.train import local_train
from tests.test_async import acfg, flush
from tests.test_e2e import Proxy, evaluator, events, make_shards, slow
from tests.test_server import FakeClient, scaled

NS = (100, 200, 300, 400)


def safa_cfg(n=4, **kw):
    s = {"name": "safa", "lag_tolerance": 2, "fraction": 0.5, "t_lim_s": 1000,
         "client": {"lr": 0.05, "batch_size": 16, "local_steps": 3}, **kw}
    return {"seed": 0, "model": "mcmahan_cnn", "min_clients": n, "strategy": s}


def rejoin(srv, fc, training_task=None, pending_task=None):
    fc.token = object()
    srv.on_hello(fc.cid, {"type": P.HELLO, "cid": fc.cid, "n_samples": fc.n,
                          "training_task": training_task, "pending_task": pending_task},
                 fc.send, lambda: None, fc.token)


def wa(pairs):
    return weighted_average(pairs)


def assert_same(tc, a, b):
    for k in a:
        np.testing.assert_array_equal(a[k], b[k])


class TestSAFAByHand(unittest.IsolatedAsyncioTestCase):
    async def test_three_rounds_classes_cfcfm_cache(self):
        """tau = 2, C = 0.5 (quota 2 of 4), n_k = 100..400. Three rounds by hand:
        classification + distribution (Eq. 3), CFCFM with compensation and the T_lim fill
        (Algorithm 1), cache / bypass aggregation (Eqs. 6-8), deprecated entry replaced."""
        c = safa_cfg()
        srv = Server(c, build_strategy(c["strategy"]))
        st = srv.strategy
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        x0 = srv.weights
        self.assertEqual([len(x.tasks()) for x in cl], [1, 1, 1, 1])     # round 1: everyone synced
        self.assertEqual(st.quota(), 2)
        # ---- round 1: c0, c1 arrive first -> both picked (nobody was picked before) -> quota
        y0a, y1a = scaled(x0, 2.0), scaled(x0, 3.0)
        cl[0].update(cl[0].tasks()[0], y0a); cl[1].update(cl[1].tasks()[0], y1a)
        await flush()
        self.assertEqual(srv.version, 1)
        w1 = srv.weights
        assert_same(self, w1, wa([(100, y0a), (200, y1a), (300, x0), (400, x0)]))   # cache: w(0) for c2, c3
        r1 = srv.commit_rows[-1]
        self.assertEqual((r1["picked"], r1["undrafted"], r1["crashed"], r1["close"]), ([0, 1], [], [2, 3], "quota"))
        # ---- round 2 start: c0, c1 up-to-date -> synced; c2, c3 (v = 0, t = 2) tolerable -> nothing
        self.assertEqual([len(x.tasks()) for x in cl], [2, 2, 1, 1])
        rs = [e for e in _events(srv) if e["ev"] == "round_start"][-1]
        self.assertEqual((rs["up_to_date"], rs["tolerable"], rs["deprecated"]), ([0, 1], [2, 3], []))
        # c0 (picked last round) -> undrafted; c2 (not picked) -> picked; c1 -> undrafted
        y0b, y2a, y1b = scaled(w1, 1.5), scaled(x0, -1.0), scaled(w1, 0.5)
        cl[0].update(cl[0].tasks()[1], y0b); await flush()
        cl[2].update(cl[2].tasks()[0], y2a); await flush()
        cl[1].update(cl[1].tasks()[1], y1b); await flush()
        self.assertEqual(srv.version, 1)                                  # quota not met: 1 picked
        st._deadline(srv, 2)                                              # T_lim: fill from Q by arrival
        await flush()
        self.assertEqual(srv.version, 2)
        w2 = srv.weights
        # Eq. 6: c0 (filled) and c2 enter; c1 keeps its round-1 entry; c3 keeps w(0)
        assert_same(self, w2, wa([(100, y0b), (200, y1a), (300, y2a), (400, x0)]))
        r2 = srv.commit_rows[-1]
        self.assertEqual((r2["picked"], r2["undrafted"], r2["crashed"], r2["close"]), ([0, 2], [1], [3], "t_lim"))
        assert_same(self, st.cache[1], y1b)                               # Eq. 8: bypass -> cache
        # ---- round 3 start: c0, c1, c2 delivered -> synced; c3 (v = 0 < t - tau = 1) deprecated
        self.assertEqual([len(x.tasks()) for x in cl], [3, 3, 2, 2])
        old3, new3 = cl[3].tasks()
        self.assertEqual(new3["preempt_task"], old3["task_id"])            # forced sync stops old training
        self.assertEqual(srv.tasks[old3["task_id"]].cancel_reason, "deprecated")
        rs = [e for e in _events(srv) if e["ev"] == "round_start"][-1]
        self.assertEqual((rs["up_to_date"], rs["deprecated"]), ([0, 1, 2], [3]))
        y1c, y0c = scaled(w2, 0.7), scaled(w2, 1.2)
        cl[1].update(cl[1].tasks()[2], y1c); await flush()                # c1 not picked in r2 -> P
        cl[0].update(cl[0].tasks()[2], y0c); await flush()                # c0 picked in r2 -> Q
        st._deadline(srv, 3)
        await flush()
        w3 = srv.weights
        # c3 deprecated and not picked: its entry is replaced by w(2) (Eq. 6); c1's bypass entry
        # y1b was overwritten by its pick y1c; c2 keeps y2a
        assert_same(self, w3, wa([(100, y0c), (200, y1c), (300, y2a), (400, w2)]))
        # the deprecated client's old update, if it still arrives, is stale
        cl[3].update(old3, scaled(x0, 9.0))
        await flush()
        self.assertEqual(cl[3].replies()[-1]["reason"], "stale")
        s = await srv.finalize()
        self.assertEqual(s["strategy"]["stats"]["rounds"], 3)
        self.assertEqual(s["strategy"]["stats"]["close"], {"quota": 1, "t_lim": 2})
        self.assertEqual(s["strategy"]["stats"]["synced"], 4 + 2 + 4 + 2)   # round 4 started: c0, c1

    async def test_tolerable_resend_accepted_and_idle_rejoin_synced(self):
        """Outage of a tolerable client: its task is cancelled, it reconnects still holding
        the update -> SAFA accepts the re-send (not deprecated). A client that rejoins with
        no work gets the current model at once."""
        c = safa_cfg(lag_tolerance=3)
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        x0 = srv.weights
        for i in (0, 1):
            cl[i].update(cl[i].tasks()[0], scaled(x0, 1.0 + i))
        await flush()
        self.assertEqual(srv.version, 1)
        t2 = cl[2].tasks()[0]
        srv.on_disconnect(2, cl[2].token, reason="hb_timeout")
        self.assertEqual(srv.tasks[t2["task_id"]].cancel_reason, "hb_timeout")
        rejoin(srv, cl[2], pending_task=t2["task_id"])
        await flush()
        self.assertEqual(len(cl[2].tasks()), 1)                           # tolerable: continue, no model
        cl[2].update(t2, scaled(x0, -2.0))
        await flush()
        self.assertEqual(cl[2].replies()[-1]["type"], P.ACK)
        self.assertEqual(srv.counters["accepted_resend"], 1)
        acc = [e for e in _events(srv) if e["ev"] == "update_accepted" and e["cid"] == 2]
        self.assertEqual(acc[-1]["resend_of_cancelled"], "hb_timeout")
        self.assertIn(2, [e[0] for e in srv.strategy.P])                  # c2 was not picked last round
        # idle rejoin: c3 lost its work (killed) -> synced with the current global model now
        srv.on_disconnect(3, cl[3].token, reason="EOF")
        rejoin(srv, cl[3])
        await flush()
        self.assertEqual(len(cl[3].tasks()), 2)
        self.assertEqual(cl[3].tasks()[1]["version"], srv.version)

    async def test_resend_of_deprecated_task_rejected(self):
        c = safa_cfg(lag_tolerance=1)
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        t3 = cl[3].tasks()[0]
        srv.on_disconnect(3, cl[3].token, reason="hb_timeout")
        for i in (0, 1):
            cl[i].update(cl[i].tasks()[0], scaled(srv.weights, 1.0))
        await flush()          # round 2 starts: c3 (v = 0 < 2 - 1) deprecated while offline
        rejoin(srv, cl[3], pending_task=t3["task_id"])
        await flush()
        self.assertEqual(cl[3].tasks()[-1]["preempt_task"], t3["task_id"])
        cl[3].update(t3, scaled(srv.weights, 2.0))
        await flush()
        self.assertEqual(cl[3].replies()[-1]["reason"], "stale")


def _events(srv):
    # FakeClient tests have no out_dir: read the server's in-memory log via a shim
    return srv._mem_events


class TestResendHook(unittest.IsolatedAsyncioTestCase):
    async def test_sync_fedavg_rejects_resend(self):
        c = {"seed": 0, "model": "mcmahan_cnn", "min_clients": 3,
             "strategy": {"name": "fedavg", "rounds": 3, "min_clients": 2,
                          "client": {"lr": 0.05, "batch_size": 16, "local_steps": 3}}}
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, 100) for i in range(3)]
        for x in cl:
            x.hello()
        await flush()
        t2 = cl[2].tasks()[0]
        srv.on_disconnect(2, cl[2].token, reason="hb_timeout")
        rejoin(srv, cl[2], pending_task=t2["task_id"])
        cl[2].update(t2, scaled(srv.weights, 2.0))                         # same round: late
        await flush()
        self.assertEqual(cl[2].replies()[-1]["reason"], "late")
        for i in (0, 1):
            cl[i].update(cl[i].tasks()[0], scaled(srv.weights, 1.0))
        await flush()
        self.assertEqual(srv.version, 1)
        cl[2].update(t2, scaled(srv.weights, 2.0))                         # model moved on: stale
        await flush()
        self.assertEqual(cl[2].replies()[-1]["reason"], "stale")
        srv2 = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv2, i, 100) for i in range(3)]
        for x in cl:
            x.hello()
        await flush()
        t2 = cl[2].tasks()[0]
        srv2.on_disconnect(2, cl[2].token, reason="hb_timeout")
        for i in (0, 1):
            cl[i].update(cl[i].tasks()[0], scaled(srv2.weights, 1.0))
        await flush()
        rejoin(srv2, cl[2], pending_task=t2["task_id"])
        cl[2].update(t2, scaled(srv2.weights, 2.0))
        await flush()
        self.assertEqual(cl[2].replies()[-1]["reason"], "stale")
        self.assertEqual(srv2.counters.get("accepted_resend", 0), 0)

    async def test_fedasync_accepts_resend_with_staleness(self):
        for max_st, ok in ((None, True), (0, False)):
            c = acfg("fedasync", n_min=2, alpha=0.6, p=0.5, max_staleness=max_st)
            srv = Server(c, build_strategy(c["strategy"]))
            a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
            a.hello(); b.hello()
            await flush()
            tb = b.tasks()[0]
            srv.on_disconnect(1, b.token, reason="hb_timeout")
            a.update(a.tasks()[0], scaled(srv.weights, 2.0))
            await flush()
            rejoin(srv, b, pending_task=tb["task_id"])
            await flush()
            self.assertEqual(len(b.tasks()), 2)                           # re-tasked at the rejoin
            b.update(tb, scaled(srv.weights, -1.0))
            await flush()
            if ok:
                self.assertEqual(b.replies()[-1]["type"], P.ACK)
                self.assertEqual(srv.version, 2)
                self.assertEqual(srv.commit_rows[-1]["staleness"], 1)
                self.assertEqual(srv.counters["accepted_resend"], 1)
                self.assertEqual(len(b.tasks()), 2)                       # keeps the rejoin task
            else:
                self.assertEqual(b.replies()[-1]["reason"], "stale")
                self.assertEqual(srv.version, 1)

    async def test_fedbuff_buffers_resend(self):
        c = acfg("fedbuff", n_min=2, buffer_size=2, server_lr=1.0)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        await flush()
        x0 = srv.weights
        tb = b.tasks()[0]
        srv.on_disconnect(1, b.token, reason="hb_timeout")
        ya, ya2, yb = scaled(x0, 2.0), scaled(x0, 0.5), scaled(x0, -1.0)
        a.update(a.tasks()[0], ya); await flush()
        a.update(a.tasks()[1], ya2); await flush()                       # flush -> v1
        x1 = srv.weights
        rejoin(srv, b, pending_task=tb["task_id"])
        b.update(tb, yb); await flush()                                   # staleness 1, base x0
        self.assertEqual(b.replies()[-1]["type"], P.ACK)
        a.update(a.tasks()[2], scaled(x1, 1.1)); await flush()            # base x1, staleness 0
        self.assertEqual(srv.version, 2)
        s = staleness_scale(1)
        ya3 = scaled(x1, 1.1)
        for k in x1:
            buf = s * (yb[k].astype(np.float64) - x0[k]) + (ya3[k].astype(np.float64) - x1[k])
            np.testing.assert_array_equal(srv.weights[k], (x1[k].astype(np.float64) + buf / 2).astype(np.float32))


class TestADD(unittest.TestCase):
    def test_paper_fig3_example(self):
        # round t: T = 17, 18, 22, 19 (MDs 1-4), theta 2, eps 1 -> MDs 1, 2, 4, D = 20
        sel, t_star, d = add_deadline({1: 17, 2: 18, 3: 22, 4: 19}, 2.0, 1.0)
        self.assertEqual((sel, t_star, d), ([1, 2, 4], 19.0, 20.0))
        # round t+1: 5, 21, 3, 19. Fig. 3 selects MDs 3, 1 (D = 6) at a gap of exactly theta;
        # Algorithm 1's strict "<" stops there (documented); just above theta it matches.
        self.assertEqual(add_deadline({1: 5, 2: 21, 3: 3, 4: 19}, 2.0, 1.0), ([3], 3.0, 4.0))
        self.assertEqual(add_deadline({1: 5, 2: 21, 3: 3, 4: 19}, 2.01, 1.0), ([3, 1], 5.0, 6.0))
        # the fastest MD is always selected even if its time exceeds theta
        self.assertEqual(add_deadline({0: 30.0, 1: 40.0}, 2.0, 0.5), ([0], 30.0, 30.5))


def add_cfg(**kw):
    s = {"name": "add", "rounds": 5, "theta_t_s": 2.0, "epsilon_s": 0.5,
         "prior_times_s": [5.0, 6.0, 9.0, 20.0],
         "client": {"lr": 0.05, "batch_size": 16, "local_steps": 3}, **kw}
    return {"seed": 0, "model": "mcmahan_cnn", "min_clients": 4, "strategy": s}


class TestADDEngine(unittest.IsolatedAsyncioTestCase):
    async def test_first_round_from_prior_and_history_selection(self):
        c = add_cfg()
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        # prior 5, 6, 9, 20: gaps 1 (< 2), 3 (stop) -> {0, 1}, D = 6 + 0.5
        self.assertEqual([len(x.tasks()) for x in cl], [1, 1, 0, 0])
        self.assertEqual(cl[0].tasks()[0]["deadline_s"], 6.5)
        # hand-made completion-time history (median of the last 3): 5, 6.5, 8, 13
        st = srv.strategy
        for cid, h in {0: [4, 5, 30], 1: [6, 6.5, 7], 2: [7, 8, 8.5], 3: [12, 13, 40]}.items():
            st.hist[cid].clear()
            for v in h:
                st.observe(cid, v)
        self.assertEqual([st.estimate(i) for i in range(4)], [5.0, 6.5, 8.0, 13.0])
        self.assertEqual(st.select(srv), [0, 1, 2])          # gaps 1.5, 1.5 (< 2), 5 (stop)
        self.assertEqual(st.round_timeout_s, 8.5)
        st.observe(0, 1.0)                                    # history keeps the last 3: 5, 30, 1 -> 5
        self.assertEqual(st.estimate(0), 5.0)

    async def test_expired_task_observed_and_round_aggregates_arrivals(self):
        c = add_cfg(prior_times_s=[5.0, 5.5, 6.0, 20.0])
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        self.assertEqual([len(x.tasks()) for x in cl], [1, 1, 1, 0])
        x0 = srv.weights
        y0, y1 = scaled(x0, 2.0), scaled(x0, 3.0)
        cl[0].update(cl[0].tasks()[0], y0); cl[1].update(cl[1].tasks()[0], y1)
        await flush()
        srv.expire(cl[2].tasks()[0]["task_id"])               # c2 misses the deadline
        await flush()
        self.assertEqual(srv.version, 1)
        assert_same(self, srv.weights, wa([(100, y0), (200, y1)]))
        st = srv.strategy
        self.assertEqual(len(st.hist[2]), 0)                  # no observation yet: c2 still busy
        self.assertIn(2, st.busy)
        self.assertNotIn(2, st.available(srv))
        self.assertEqual(len(cl[2].tasks()), 1)               # round 1 did not re-select c2
        self.assertNotIn("preempt_task", cl[2].tasks()[0])
        t2 = cl[2].tasks()[0]
        srv.strategy.hist[2].clear()
        cl[2].update(t2, y1)
        await flush()
        self.assertEqual(cl[2].replies()[-1]["reason"], "late")
        self.assertNotIn(2, st.busy)                          # available again
        self.assertEqual(len(st.hist[2]), 1)                  # true (late) completion time observed
        ev = [e for e in _events(srv) if e["ev"] == "add_late_observed"]
        self.assertEqual(ev[-1]["cid"], 2)

    async def test_busy_client_left_records_lower_bound(self):
        c = add_cfg(prior_times_s=[5.0, 5.5, 6.0, 20.0])
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        t2 = cl[2].tasks()[0]
        srv.expire(t2["task_id"])
        await flush()
        srv.on_disconnect(2, cl[2].token, reason="hb_timeout")
        st = srv.strategy
        self.assertNotIn(2, st.busy)
        self.assertEqual(len(st.hist[2]), 1)                  # elapsed time at expiry (lower bound)


def probes(fc, phase=None):
    return [h for h, _ in fc.inbox if h["type"] == P.PROBE]


def reply_probe(srv, fc, header, step_s=None, nbytes=100):
    srv.on_message(fc.cid, {"type": P.PROBE_REPLY, "probe_id": header["probe_id"], "step_s": step_s},
                   {}, nbytes, fc.token)


class TestADDStateReport(unittest.IsolatedAsyncioTestCase):
    """Phase 5.5 (planner 1a): idle unselected clients report state every round (timed probe)."""

    async def test_probe_estimate_by_hand(self):
        c = add_cfg(prior_compute_s=[1.0, 1.5, 2.0, 8.0], probe_bytes=1000, probe_delay_s=0)
        srv = Server(c, build_strategy(c["strategy"]))
        clock = [0.0]
        srv.now = lambda: clock[0]
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        st, mb = srv.strategy, srv.model_bytes
        self.assertEqual([len(x.tasks()) for x in cl], [1, 1, 0, 0])      # {0, 1} selected
        self.assertEqual([len(probes(x)) for x in cl], [0, 0, 1, 1])      # idle unselected probed
        p0 = probes(cl[2])[0]
        self.assertEqual(p0["reply_bytes"], 0)
        clock[0] = 0.1
        reply_probe(srv, cl[2], p0)                                       # t0 = 0.1
        reply_probe(srv, cl[3], probes(cl[3])[0])
        await flush()
        p1 = probes(cl[2])[1]
        self.assertEqual(p1["reply_bytes"], 1000)
        self.assertEqual(cl[2].inbox[-1][1]["p"].nbytes, 1000)
        clock[0] = 0.1004
        reply_probe(srv, cl[2], p1, step_s=None, nbytes=1100)            # t1 = 0.0004 (+ after t0)
        reply_probe(srv, cl[3], probes(cl[3])[1], step_s=0.5, nbytes=1100)
        await flush()
        # t1 is measured from the phase-1 send (at 0.1): 0.0004 s; t1 - t0 < 0 -> clamped to 0
        self.assertAlmostEqual(st.hist[2][-1], 0.1 + 0 + 2.0 + 0.1, places=6)   # prior compute
        self.assertAlmostEqual(st.hist[3][-1], 0.1 + 0 + 3 * 0.5 + 0.1, places=6)  # K x reported step
        self.assertEqual(st.n_probe_estimates, 2)
        tr = srv.traffic
        self.assertEqual((tr[2]["probe_down"], tr[2]["probe_up"]), (200, 1200))
        self.assertEqual(tr[0]["probe_down"], 0)
        self.assertEqual(srv.bytes_probe_recv, 2400)
        ev = [e for e in _events(srv) if e["ev"] == "add_probe"]
        self.assertEqual([e["compute_src"] for e in ev], ["prior", "measured"])

    async def test_link_scaled_to_model_size(self):
        c = add_cfg(prior_compute_s=[1.0, 1.5, 2.0, 8.0], probe_bytes=1000, probe_delay_s=0)
        srv = Server(c, build_strategy(c["strategy"]))
        clock = [0.0]
        srv.now = lambda: clock[0]
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        clock[0] = 0.05
        reply_probe(srv, cl[2], probes(cl[2])[0])          # t0 = 0.05 (sent at 0)
        await flush()
        clock[0] = 0.05 + 0.25
        reply_probe(srv, cl[2], probes(cl[2])[1])          # t1 = 0.25 (sent at 0.05)
        await flush()
        mb = srv.model_bytes
        link = 0.05 + (0.25 - 0.05) * (2 * mb) / (2 * 1000)
        self.assertAlmostEqual(srv.strategy.hist[2][-1], link + 2.0 + 0.1, places=6)

    async def test_no_probe_for_busy_or_disabled_and_left_client(self):
        c = add_cfg(prior_times_s=[5.0, 5.5, 6.0, 20.0], probe_delay_s=0)
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        self.assertEqual([len(probes(x)) for x in cl], [0, 0, 0, 1])
        srv.on_disconnect(3, cl[3].token, reason="hb_timeout")             # probe never answered
        self.assertNotIn(3, srv.strategy.probing)
        self.assertEqual(srv._probes, {})
        # c2 expires -> busy: not probed in the next round
        y = scaled(srv.weights, 2.0)
        cl[0].update(cl[0].tasks()[0], y); cl[1].update(cl[1].tasks()[0], y)
        await flush()
        srv.expire(cl[2].tasks()[0]["task_id"])
        await flush()
        self.assertIn(2, srv.strategy.busy)
        self.assertEqual(len(probes(cl[2])), 0)
        c = add_cfg(state_report=False)
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, NS[i]) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        self.assertEqual(sum(len(probes(x)) for x in cl), 0)

    def test_tcp_probe_round_trip(self):
        """Real clients answer probes; the never-selected client gets fresh estimates."""
        torch.set_num_threads(1)
        with tempfile.TemporaryDirectory() as d:
            strat = {"name": "add", "rounds": 3, "theta_t_s": 0.5, "epsilon_s": 5.0,
                     "prior_times_s": [1.0, 50.0], "prior_compute_s": [0.1, 0.2],
                     "client": {"lr": 0.05, "batch_size": 16, "local_steps": 3}}

            async def scenario(shards):
                cfg = {"seed": 0, "model": "mcmahan_cnn", "min_clients": 2, "out_dir": d, "strategy": strat,
                       "max_wall_s": 60}
                srv = Server(cfg, build_strategy(strat), evaluator, d)
                st = asyncio.ensure_future(serve_tcp(srv, "127.0.0.1", 17971, grace_s=0.2))
                await asyncio.sleep(0.2)
                cl = [asyncio.ensure_future(run_client("127.0.0.1:17971", i, shards[i], "mcmahan_cnn",
                                                       train_fn=slow(0.3))) for i in (0, 1)]
                summary = await asyncio.wait_for(st, 60)
                await asyncio.wait_for(asyncio.gather(*cl), 10)
                return summary

            summary = asyncio.run(scenario(make_shards(d, 2)))
            ev = events(d)
        est = [e for e in ev if e["ev"] == "add_probe" and e.get("estimate_s") is not None]
        self.assertTrue(est, ev)
        # c1 (prior 50 s, never trained) is probed first: compute from the calibration prior;
        # the fresh estimate (~0.5 s) replaces the stale prior, so c1 is selected afterwards
        self.assertEqual((est[0]["cid"], est[0]["compute_src"]), (1, "prior"))
        self.assertTrue(all(e["compute_src"] == "measured" for e in est if e["cid"] == 0))
        sel1 = [e for e in ev if e["ev"] == "add_deadline" and 1 in e["selected"]]
        self.assertTrue(sel1 and sel1[0]["t"] > est[0]["t"])
        self.assertTrue(all(e["t1_s"] > 0 and e["t0_s"] > 0 for e in est))
        tr = summary["traffic"]
        self.assertGreaterEqual(tr["probe_up"], len(est) * 256 * 1024)
        for cid in (0, 1):
            n = sum(e["cid"] == cid for e in est)
            self.assertGreaterEqual(tr["per_client"][str(cid)].get("probe_down", 0), n * 256 * 1024)
        self.assertEqual(summary["strategy"]["probe_estimates"], len(est))


class TestFedAvgPreemptsStale(unittest.IsolatedAsyncioTestCase):
    async def test_expired_task_preempted_on_next_dispatch(self):
        c = {"seed": 0, "model": "mcmahan_cnn", "min_clients": 3,
             "strategy": {"name": "fedavg", "rounds": 3, "min_clients": 2, "round_timeout_s": 1000,
                          "client": {"lr": 0.05, "batch_size": 16, "local_steps": 3}}}
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, 100) for i in range(3)]
        for x in cl:
            x.hello()
        await flush()
        t2 = cl[2].tasks()[0]
        for i in (0, 1):
            cl[i].update(cl[i].tasks()[0], scaled(srv.weights, 1.0))
        await flush()
        srv.expire(t2["task_id"])
        await flush()
        self.assertEqual(srv.version, 1)
        nxt = cl[2].tasks()[-1]
        self.assertEqual(nxt.get("preempt_task"), t2["task_id"])
        self.assertNotIn("preempt_task", cl[0].tasks()[-1])


class TestPreempt(unittest.TestCase):
    def test_local_train_stops_on_event(self):
        torch.set_num_threads(1)
        from fl.models import build_model
        rng = np.random.default_rng(0)
        x = rng.integers(0, 256, (32, 28, 28), dtype=np.uint8)
        y = rng.integers(0, 10, 32, dtype=np.uint8)
        ev = threading.Event()
        ev.set()
        out = local_train(build_model("mcmahan_cnn", 0), x, y,
                          {"lr": 0.05, "batch_size": 8, "local_steps": 5, "_stop": ev}, 0)
        self.assertEqual((out["n_steps"], out.get("aborted")), (0, True))
        ev.clear()
        out = local_train(build_model("mcmahan_cnn", 0), x, y,
                          {"lr": 0.05, "batch_size": 8, "local_steps": 5, "_stop": ev}, 0)
        self.assertEqual((out["n_steps"], out.get("aborted")), (5, None))


class TestOutagesTCP(unittest.TestCase):
    """In-process outages over real TCP (blackhole proxy, as tests/test_e2e.py)."""

    def _blackhole_run(self, strat, d, port, hold_s=2.0):
        torch.set_num_threads(1)

        async def scenario(shards):
            cfg = {"seed": 0, "model": "mcmahan_cnn", "min_clients": 3, "out_dir": d, "strategy": strat,
                   "hb_interval_s": 0.1, "hb_timeout_s": 0.8, "max_wall_s": 60}
            srv = Server(cfg, build_strategy(strat), evaluator, d)
            st = asyncio.ensure_future(serve_tcp(srv, "127.0.0.1", port, grace_s=0.2))
            proxy = Proxy(port)
            await proxy.start(port + 1)
            await asyncio.sleep(0.2)
            first = {"done": False}

            def c2_train(*a):
                if not first["done"]:
                    first["done"] = True
                    proxy.blackhole = True
                    import time
                    time.sleep(0.3)
                return local_train(*a)

            kw = dict(hb_interval_s=0.1, hb_timeout_s=0.8, retry_s=0.2, max_retry_s=0.2, connect_timeout_s=0.5)
            cl = [asyncio.ensure_future(run_client(f"127.0.0.1:{port}", i, shards[i], "mcmahan_cnn",
                                                   train_fn=slow(0.3), **kw)) for i in (0, 1)]
            cl.append(asyncio.ensure_future(run_client(f"127.0.0.1:{port + 1}", 2, shards[2], "mcmahan_cnn",
                                                       train_fn=c2_train, **kw)))
            while not proxy.blackhole:
                await asyncio.sleep(0.02)
            await asyncio.sleep(hold_s)
            proxy.blackhole = False
            summary = await asyncio.wait_for(st, 90)
            await asyncio.wait_for(asyncio.gather(*cl), 10)
            return summary

        shards = make_shards(d, 3)
        return asyncio.run(scenario(shards)), events(d)

    def test_safa_outage_resend_accepted(self):
        strat = {"name": "safa", "lag_tolerance": 100, "fraction": 0.5, "t_lim_s": 4.0, "rounds": 10,
                 "client": {"lr": 0.05, "batch_size": 16, "local_steps": 2}}
        with tempfile.TemporaryDirectory() as d:
            summary, ev = self._blackhole_run(strat, d, 17931)
            self.assertEqual(summary["stop_reason"], "rounds_done")
            self.assertTrue(any(e["ev"] == "leave" and e["cid"] == 2 for e in ev))
            self.assertTrue(any(e["ev"] == "join" and e["cid"] == 2 and e["rejoin"] for e in ev))
            acc = [e for e in ev if e["ev"] == "update_accepted" and e["cid"] == 2]
            self.assertTrue(any(e.get("resend_of_cancelled") for e in acc), "re-send not accepted")
            self.assertGreaterEqual(summary["counters"]["accepted_resend"], 1)

    def test_safa_outage_deprecated_resend_rejected(self):
        strat = {"name": "safa", "lag_tolerance": 1, "fraction": 0.5, "t_lim_s": 4.0, "rounds": 10,
                 "client": {"lr": 0.05, "batch_size": 16, "local_steps": 2}}
        with tempfile.TemporaryDirectory() as d:
            summary, ev = self._blackhole_run(strat, d, 17941)
            self.assertEqual(summary["stop_reason"], "rounds_done")
            rej = [e for e in ev if e["ev"] == "update_rejected" and e["cid"] == 2]
            self.assertTrue(rej and all(e["reason"] == "stale" for e in rej), rej)
            self.assertTrue(any(e["ev"] == "update_accepted" and e["cid"] == 2 for e in ev))

    def test_fedasync_outage_resend_accepted(self):
        strat = {"name": "fedasync", "alpha": 0.6, "max_versions": 40,
                 "client": {"lr": 0.05, "batch_size": 16, "local_steps": 2}}
        with tempfile.TemporaryDirectory() as d:
            summary, ev = self._blackhole_run(strat, d, 17951)
            self.assertEqual(summary["stop_reason"], "max_versions")
            acc = [e for e in ev if e["ev"] == "update_accepted" and e["cid"] == 2 and e.get("resend_of_cancelled")]
            self.assertTrue(acc and acc[0]["staleness"] >= 1, acc)

    def test_safa_preempts_deprecated_training(self):
        """tau = 1: the slow c2 misses round 1, is deprecated at round 2 while training, gets
        a preempting task, aborts the old training (never sent) and contributes later."""
        torch.set_num_threads(1)
        strat = {"name": "safa", "lag_tolerance": 1, "fraction": 0.5, "t_lim_s": 6.0, "rounds": 4,
                 "client": {"lr": 0.05, "batch_size": 16, "local_steps": 2}}

        async def scenario(d, shards, port):
            cfg = {"seed": 0, "model": "mcmahan_cnn", "min_clients": 3, "out_dir": d, "strategy": strat,
                   "max_wall_s": 60}
            srv = Server(cfg, build_strategy(strat), evaluator, d)
            st = asyncio.ensure_future(serve_tcp(srv, "127.0.0.1", port, grace_s=0.2))
            await asyncio.sleep(0.2)
            fns = {0: slow(0.1), 1: slow(0.1), 2: slow(1.5)}
            cl = [asyncio.ensure_future(run_client(f"127.0.0.1:{port}", i, shards[i], "mcmahan_cnn",
                                                   train_fn=fns[i])) for i in range(3)]
            summary = await asyncio.wait_for(st, 90)
            await asyncio.wait_for(asyncio.gather(*cl), 10)
            return summary

        with tempfile.TemporaryDirectory() as d:
            summary = asyncio.run(scenario(d, make_shards(d, 3), 17961))
            ev = events(d)
            self.assertEqual(summary["stop_reason"], "rounds_done")
            dep = [e["task"] for e in ev if e["ev"] == "task_cancelled" and e.get("reason") == "deprecated"]
            self.assertTrue(dep, "no deprecated task")
            judged = {e["task"] for e in ev if e["ev"] in ("update_accepted", "update_rejected")}
            self.assertFalse(set(dep) & judged, "a preempted training was still sent")
            self.assertTrue(any(e["ev"] == "update_accepted" and e["cid"] == 2 for e in ev))


if __name__ == "__main__":
    unittest.main()


class TestBytesMetrics(unittest.TestCase):
    def test_mb_to_target(self):
        from fl import metrics
        rows = [{"version": 0, "t_commit_s": 0, "accuracy": 0.1, "bytes_down": 0, "bytes_up": 0},
                {"version": 3, "t_commit_s": 20, "accuracy": 0.72, "bytes_down": 30_000_000, "bytes_up": 12_500_000},
                {"version": 5, "t_commit_s": 30, "accuracy": 0.8, "bytes_down": 50_000_000, "bytes_up": 20_000_000}]
        self.assertEqual(metrics.mb_to_target(rows, 0.7), {"target": 0.7, "mb": 42.5, "version": 3, "censored": False})
        self.assertEqual(metrics.mb_to_target(rows, 0.9)["censored"], True)
        self.assertEqual(metrics.mb_to_target(rows, None)["mb"], None)
