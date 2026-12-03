"""Server rules with a fake transport: dispatch, accept, and every rejection reason."""
import asyncio
import unittest
from collections import OrderedDict

import numpy as np

from fl import protocol as P
from fl.server import Server, derive_seed
from fl.strategies import build_strategy
from fl.strategies.fedavg import weighted_average


class FakeClient:
    def __init__(self, srv, cid, n):
        self.srv, self.cid, self.n, self.inbox, self.token = srv, cid, n, [], object()

    async def send(self, header, tensors=None):
        self.inbox.append((header, tensors))
        return 100

    def hello(self):
        self.srv.on_hello(self.cid, {"type": P.HELLO, "cid": self.cid, "n_samples": self.n},
                          self.send, lambda: None, self.token)

    def tasks(self):
        return [h for h, _ in self.inbox if h["type"] == P.TASK]

    def update(self, task_header, weights, task_id=None, base_version=None):
        h = {"type": P.UPDATE, "task_id": task_header["task_id"] if task_id is None else task_id,
             "base_version": task_header["version"] if base_version is None else base_version,
             "n_samples": self.n, "n_steps": 1, "train_loss": 0.0, "t_train_s": 0.0,
             "timing": {"recv_done_unix": task_header["t_dispatch_unix"] + 0.1,
                        "train_start_unix": task_header["t_dispatch_unix"] + 0.1,
                        "train_end_unix": task_header["t_dispatch_unix"] + 0.3,
                        "upload_start_unix": task_header["t_dispatch_unix"] + 0.3}}
        self.srv.on_message(self.cid, h, weights, 100, self.token)

    def replies(self):
        return [h for h, _ in self.inbox if h["type"] in (P.ACK, P.REJECT)]


def cfg(server=None, **strategy):
    s = {"name": "fedavg", "rounds": 2, "fraction": 1.0}
    s.update(strategy)
    return {"seed": 0, "model": "mcmahan_cnn", "min_clients": 2, "strategy": s, **(server or {})}


def scaled(weights, f):
    return OrderedDict((k, (v * f).astype(np.float32)) for k, v in weights.items())


class TestWeightedAverage(unittest.TestCase):
    def test_exact(self):
        a = OrderedDict(w=np.array([1.0, 2.0], np.float32))
        b = OrderedDict(w=np.array([3.0, 6.0], np.float32))
        out = weighted_average([(1, a), (3, b)])
        np.testing.assert_allclose(out["w"], [2.5, 5.0])
        self.assertEqual(out["w"].dtype, np.float32)


class TestServerRules(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        c = cfg()
        self.srv = Server(c, build_strategy(c["strategy"]))
        self.c0, self.c1 = FakeClient(self.srv, 0, 100), FakeClient(self.srv, 1, 300)

    async def flush(self):
        for _ in range(5):
            await asyncio.sleep(0)

    async def test_start_and_aggregate(self):
        self.c0.hello()
        self.assertFalse(self.srv.started)
        self.c1.hello()
        await self.flush()
        self.assertTrue(self.srv.started)
        t0, t1 = self.c0.tasks()[0], self.c1.tasks()[0]
        self.assertEqual(t0["seed"], derive_seed(0, 0, 0))
        w0 = self.srv.weights
        self.c0.update(t0, scaled(w0, 0.0))
        self.assertEqual(self.srv.version, 0)  # waits for both
        self.c1.update(t1, scaled(w0, 2.0))
        await self.flush()
        self.assertEqual(self.srv.version, 1)
        k = next(iter(w0))
        np.testing.assert_allclose(self.srv.weights[k], w0[k] * 1.5, rtol=1e-6)  # (100*0+300*2)/400
        self.assertEqual(len(self.c0.tasks()), 2)  # round 1 dispatched

    async def test_rejections(self):
        self.c0.hello(); self.c1.hello()
        await self.flush()
        t0, t1 = self.c0.tasks()[0], self.c1.tasks()[0]
        w = self.srv.weights
        self.c0.update(t0, w, task_id=999)                        # unknown
        self.c0.update(t1, w)                                     # c1's task from c0
        self.c0.update(t0, w)                                     # accepted
        self.c0.update(t0, w)                                     # duplicate
        await self.flush()
        reasons = [h.get("reason") for h in self.c0.replies() if h["type"] == P.REJECT]
        self.assertEqual(reasons, ["unknown_task", "wrong_client", "duplicate"])
        self.assertEqual(self.srv.counters["accepted"], 1)

    async def _bad_update_ends_task(self, mutate, base_version=None):
        """R1/R2: a rejected update of the sender's outstanding task ends that task, so the
        synchronous round (no timeout here) finishes without it instead of hanging."""
        c = cfg(min_clients=1)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        await self.flush()
        ta, tb = a.tasks()[0], b.tasks()[0]
        a.update(ta, mutate(srv.weights), base_version=base_version)
        b.update(tb, srv.weights)
        await self.flush()
        self.assertEqual(srv.tasks[ta["task_id"]].state, "rejected")
        self.assertEqual(srv.version, 1)                          # round 0 committed with b only
        self.assertEqual(srv.commit_rows[0]["clients"], [1])
        a.update(ta, srv.weights)                                 # re-send of the same task
        await self.flush()
        return [h["reason"] for h in a.replies() if h["type"] == P.REJECT]

    async def test_version_mismatch_ends_task(self):
        r = await self._bad_update_ends_task(lambda w: w, base_version=5)
        self.assertEqual(r, ["version_mismatch", "duplicate"])

    async def test_bad_shape_ends_task(self):
        r = await self._bad_update_ends_task(lambda w: OrderedDict(list(w.items())[:-1]))
        self.assertEqual(r[0], "bad_shape")

    async def test_bad_dtype_ends_task(self):
        r = await self._bad_update_ends_task(
            lambda w: OrderedDict((k, v.astype(np.float64)) for k, v in w.items()))
        self.assertEqual(r[0], "bad_dtype")

    async def test_non_finite_ends_task(self):
        def nan(w):
            out = OrderedDict((k, v.copy()) for k, v in w.items())
            next(iter(out.values())).flat[3] = np.nan
            return out
        self.assertEqual((await self._bad_update_ends_task(nan))[0], "non_finite")
        inf = lambda w: OrderedDict((k, np.full_like(v, np.inf)) for k, v in w.items())
        self.assertEqual((await self._bad_update_ends_task(inf))[0], "non_finite")

    async def _timeout_round(self, n_return):
        c = cfg(server={"min_clients": 3}, round_timeout_s=0.2, min_clients=2, rounds=5)
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, 100) for i in range(3)]
        for x in cl:
            x.hello()
        await self.flush()
        for x in cl[:n_return]:
            x.update(x.tasks()[0], srv.weights)
        await asyncio.sleep(0.3)                                  # the others miss the timeout
        late = cl[2]
        late.update(late.tasks()[0], srv.weights)
        await self.flush()
        return srv, [h["reason"] for h in late.replies() if h["type"] == P.REJECT]

    async def test_timeout_aggregates_with_min_clients(self):
        srv, late = await self._timeout_round(2)
        self.assertEqual(srv.version, 1)                          # aggregated over c0, c1
        self.assertEqual(srv.commit_rows[0]["clients"], [0, 1])
        self.assertEqual(late, ["late"])
        r0 = [t.state for t in srv.tasks.values() if t.round == 0]
        self.assertEqual(sorted(r0), ["done", "done", "expired"])
        self.assertEqual(len(srv.clients[0].send.__self__.tasks()), 2)  # round 1 started

    async def test_timeout_skips_round_below_min_clients(self):
        srv, late = await self._timeout_round(1)
        self.assertEqual(srv.version, 0)                          # skipped: model unchanged
        self.assertEqual(srv.counters["rounds_skipped"], 1)
        r0 = [t.state for t in srv.tasks.values() if t.round == 0]
        self.assertEqual(sorted(r0), ["done", "expired", "expired"])
        self.assertEqual(late, ["late"])
        self.assertEqual(srv.strategy.round, 1)                   # the skipped round counts

    async def test_round_waits_for_min_clients(self):
        c = cfg(min_clients=2)
        c["min_clients"] = 1                                      # server may start with one
        srv = Server(c, build_strategy(c["strategy"]))
        a = FakeClient(srv, 0, 100)
        a.hello()
        await self.flush()
        self.assertTrue(srv.started)
        self.assertEqual(a.tasks(), [])                           # waiting, not dispatching
        b = FakeClient(srv, 1, 100)
        b.hello()
        await asyncio.sleep(0.6)
        self.assertEqual(len(a.tasks()), 1)
        self.assertEqual(len(b.tasks()), 1)

    async def test_disconnect_cancels_task(self):
        c = cfg(min_clients=1)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 300)
        a.hello(); b.hello()
        await self.flush()
        a.update(a.tasks()[0], srv.weights)
        srv.on_disconnect(1, b.token)
        await self.flush()
        self.assertEqual(srv.version, 1)
        self.assertEqual(srv.counters["cancelled"], 1)
        self.assertEqual(len(b.tasks()), 1)  # not selected again while disconnected
        # it reconnects and re-sends its update after the model moved on: stale
        b2 = FakeClient(srv, 1, 300)
        b2.hello()
        await self.flush()
        b2.update(b.tasks()[0], srv.weights)
        await self.flush()
        self.assertEqual([h["reason"] for h in b2.replies() if h["type"] == P.REJECT], ["stale"])

    async def test_seed_uses_client_task_count(self):
        """R3: seed = derive_seed(run_seed, cid, k), k = tasks sent to that client before.
        With fraction 1 and no dropouts k == round, so Phase 1 seeds are unchanged."""
        c = cfg(rounds=3)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        for r in range(3):
            await self.flush()
            for x in (a, b):
                t = x.tasks()[r]
                self.assertEqual(t["k"], t["round"])
                self.assertEqual(t["seed"], derive_seed(0, x.cid, t["round"]))
                x.update(t, srv.weights)
        await self.flush()
        self.assertEqual(srv.stop_reason, "rounds_done")
        # fraction 0.5: one client per round, so a client's k lags the round number
        c = cfg(rounds=6, fraction=0.5, min_clients=1)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        for _ in range(6):
            await self.flush()
            for x in (a, b):
                ts = [t for t in x.tasks() if srv.tasks[t["task_id"]].state == "outstanding"]
                for t in ts:
                    x.update(t, srv.weights)
        await self.flush()
        for x in (a, b):
            ks = [t["k"] for t in x.tasks()]
            self.assertEqual(ks, list(range(len(ks))))
            self.assertEqual([t["seed"] for t in x.tasks()], [derive_seed(0, x.cid, k) for k in ks])
        self.assertTrue(any(t["k"] != t["round"] for x in (a, b) for t in x.tasks()))

    async def test_eval_cadence(self):
        """R4: evaluate every N-th version; skipped versions are logged; final always evaluated."""
        c = cfg(server={"eval_every_versions": 2}, rounds=3)
        evals = []
        srv = Server(c, build_strategy(c["strategy"]), evaluator=lambda w: evals.append(1) or {"accuracy": 0.5, "loss": 1.0})
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        for r in range(3):
            await self.flush()
            for x in (a, b):
                x.update(x.tasks()[r], srv.weights)
        await self.flush()
        summary = await srv.finalize()
        self.assertEqual(sorted(r["version"] for r in srv.eval_rows), [0, 2, 3])
        self.assertEqual(srv.counters["eval_skipped"], 2)          # versions 1 and 3 at commit time
        self.assertEqual(summary["final_version_evaluated"], 3)
        # min interval: versions committed within 1 h of the last eval are skipped
        c = cfg(server={"eval_min_interval_s": 3600}, rounds=2)
        srv = Server(c, build_strategy(c["strategy"]), evaluator=lambda w: {"accuracy": 0.5, "loss": 1.0})
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        for r in range(2):
            await self.flush()
            for x in (a, b):
                x.update(x.tasks()[r], srv.weights)
        await self.flush()
        await srv.finalize()
        self.assertEqual(sorted(r["version"] for r in srv.eval_rows), [0, 2])  # 0, then final

    async def test_timing_breakdown(self):
        self.c0.hello(); self.c1.hello()
        await self.flush()
        for x in (self.c0, self.c1):
            x.update(x.tasks()[0], self.srv.weights)
        await self.flush()
        row = self.srv.timing_rows[0]
        self.assertAlmostEqual(row["download_s"], 0.1, places=3)
        self.assertAlmostEqual(row["compute_s"], 0.2, places=3)
        self.assertAlmostEqual(row["queue_s"], 0.0, places=3)
        tm = self.srv.timing_summary()
        self.assertIn("idle_wait_s", tm["clients"]["0"])
        self.assertIn("aggregation_s", tm)

    async def test_stale_rejected_by_strategy(self):
        self.c0.hello(); self.c1.hello()
        await self.flush()
        t0 = self.c0.tasks()[0]
        self.srv.version = 7  # simulate the global model moving on
        self.c0.update(t0, self.srv.weights, base_version=t0["version"])
        await self.flush()
        self.assertEqual(self.c0.replies()[-1]["reason"], "stale")


if __name__ == "__main__":
    unittest.main()
