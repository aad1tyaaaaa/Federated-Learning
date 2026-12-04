"""Phase 4: asynchronous methods (FedAsync, FedBuff) and the async plumbing.

Hand-computed checks use the real Server with a fake transport (tests/test_server.py);
end-to-end runs use the real engine over TCP (tests/test_methods.py helpers).
"""
import asyncio
import math
import os
import tempfile
import unittest
from collections import OrderedDict

import numpy as np

from fl import metrics
from fl import protocol as P
from fl.server import Server, derive_seed
from fl.strategies import build_strategy
from fl.strategies.fedasync import mix, staleness_weight
from fl.strategies.fedavg import weighted_average
from fl.strategies.fedbuff import staleness_scale
from tests.test_e2e import make_shards
from tests.test_methods import run
from tests.test_server import FakeClient, scaled


def acfg(name, n_min=1, server=None, **kw):
    s = {"name": name, "client": {"lr": 0.05, "batch_size": 16, "local_steps": 3}, **kw}
    return {"seed": 0, "model": "mcmahan_cnn", "min_clients": n_min, "strategy": s, **(server or {})}


def f64(w):
    return OrderedDict((k, v.astype(np.float64)) for k, v in w.items())


async def flush():
    for _ in range(5):
        await asyncio.sleep(0)


class TestFormulas(unittest.TestCase):
    def test_staleness_functions_hand_computed(self):
        self.assertEqual(staleness_weight("constant", 7), 1.0)
        self.assertAlmostEqual(staleness_weight("polynomial", 0, p=0.5), 1.0)
        self.assertAlmostEqual(staleness_weight("polynomial", 3, p=0.5), 0.5)          # 4^-0.5
        self.assertAlmostEqual(staleness_weight("polynomial", 7, p=1.0), 0.125)        # 8^-1
        self.assertEqual(staleness_weight("hinge", 4, h=10, b=4), 1.0)                 # d <= b
        self.assertAlmostEqual(staleness_weight("hinge", 6, h=10, b=4), 1 / 21)        # 1/(10*2+1)
        self.assertAlmostEqual(staleness_weight("hinge", 5, h=2, b=4), 1 / 3)
        with self.assertRaises(ValueError):
            staleness_weight("exp", 1)
        self.assertAlmostEqual(staleness_scale(0), 1.0)
        self.assertAlmostEqual(staleness_scale(3), 0.5)                                # 1/sqrt(4)

    def test_mix_hand_computed(self):
        x = OrderedDict(w=np.array([1.0, 2.0], np.float32))
        y = OrderedDict(w=np.array([3.0, 6.0], np.float32))
        out = mix(x, y, 0.25)
        np.testing.assert_allclose(out["w"], [1.5, 3.0])
        self.assertEqual(out["w"].dtype, np.float32)
        self.assertTrue(np.array_equal(mix(x, y, 1.0)["w"], y["w"]))

    def test_configs(self):
        s = build_strategy({"name": "fedasync", "client": {"local_steps": 5}})
        self.assertEqual((s.alpha, s.staleness_fn, s.p, s.rho), (0.6, "polynomial", 0.5, 0.005))
        self.assertEqual(s.client_config(None, 0)["mu"], 0.005)      # rho via the FedProx path
        self.assertNotIn("mu", build_strategy({"name": "fedasync", "rho": 0}).client_config(None, 0))
        b = build_strategy({"name": "fedbuff"})
        self.assertEqual((b.K, b.eta_g, b.max_staleness), (2, 1.0, None))
        with self.assertRaises(ValueError):
            build_strategy({"name": "fedbuff", "rounds": 10})
        with self.assertRaises(ValueError):
            build_strategy({"name": "fedasync", "round_timeout_s": 30})

    def test_staleness_stats(self):
        st = metrics.staleness_stats([(0, 0), (1, 2), (1, 4), (0, 0), (2, 1)])
        self.assertEqual((st["n"], st["mean"], st["p50"], st["max"]), (5, 1.4, 1, 4))
        self.assertEqual(st["per_client"]["1"]["mean"], 3.0)
        self.assertEqual(metrics.staleness_stats([]), {"n": 0, "per_client": {}})


class TestFedAsyncEngine(unittest.IsolatedAsyncioTestCase):
    async def test_single_client_alpha1_constant_replaces_model(self):
        c = acfg("fedasync", alpha=1.0, staleness_fn="constant")
        srv = Server(c, build_strategy(c["strategy"]))
        a = FakeClient(srv, 0, 100)
        a.hello()
        await flush()
        for i in range(3):
            y = scaled(srv.weights, 1.5 + i)
            a.update(a.tasks()[i], y)
            await flush()
            self.assertEqual(srv.version, i + 1)
            for k in y:
                self.assertTrue(np.array_equal(srv.weights[k], y[k]))
        self.assertEqual(len(a.tasks()), 4)   # a new task right after each processed update

    async def test_mixing_and_stale_update_down_weighted(self):
        c = acfg("fedasync", n_min=2, alpha=0.6, p=0.5)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        await flush()
        x0 = srv.weights
        ya, yb = scaled(x0, 2.0), scaled(x0, -1.0)
        a.update(a.tasks()[0], ya)        # staleness 0: a_t = 0.6
        await flush()
        x1 = srv.weights
        b.update(b.tasks()[0], yb)        # slow client: base 0, now version 1 -> staleness 1
        await flush()
        self.assertEqual(srv.version, 2)
        a1 = 0.6 / math.sqrt(2)
        for k in x0:
            e1 = (0.4 * x0[k].astype(np.float64) + 0.6 * ya[k].astype(np.float64)).astype(np.float32)
            np.testing.assert_array_equal(x1[k], e1)
            e2 = ((1 - a1) * e1.astype(np.float64) + a1 * yb[k].astype(np.float64)).astype(np.float32)
            np.testing.assert_array_equal(srv.weights[k], e2)
        self.assertEqual([r["staleness"] for r in srv.commit_rows], [0, 1])
        self.assertAlmostEqual(srv.commit_rows[1]["alpha_t"], round(a1, 6))
        self.assertEqual(srv.counters.get("rejected_stale", 0), 0)   # down-weighted, not rejected
        s = await srv.finalize()
        self.assertEqual(s["metrics"]["staleness"]["max"], 1)
        self.assertEqual(s["metrics"]["accepted_by_client"], {"0": 1, "1": 1})

    async def test_max_staleness_rejects_and_reassigns(self):
        c = acfg("fedasync", n_min=2, max_staleness=0)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        await flush()
        a.update(a.tasks()[0], scaled(srv.weights, 2.0))
        await flush()
        b.update(b.tasks()[0], scaled(srv.weights, 3.0))   # staleness 1 > 0
        await flush()
        self.assertEqual(b.replies()[-1]["reason"], "stale")
        self.assertEqual(srv.version, 1)
        self.assertEqual(srv.counters["rejected_stale"], 1)
        self.assertEqual(len(b.tasks()), 2)                 # gets a fresh task
        self.assertEqual(b.tasks()[1]["version"], 1)
        s = await srv.finalize()
        self.assertEqual(s["metrics"]["rejected_by_reason"], {"stale": 1})

    async def test_rejoin_gets_new_task(self):
        c = acfg("fedasync", n_min=2)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        await flush()
        srv.on_disconnect(1, b.token)
        self.assertNotIn(1, srv.strategy.outstanding)
        b.token = object()
        b.hello()
        await flush()
        self.assertEqual(len(b.tasks()), 2)
        self.assertEqual(srv.strategy.outstanding[1], b.tasks()[1]["task_id"])

    async def test_paired_seeds(self):
        """Every task's seed is derive_seed(run_seed, cid, k): identical across methods for
        the same client task index, whatever the arrival order."""
        for name in ("fedasync", "fedbuff"):
            c = acfg(name, n_min=2)
            srv = Server(c, build_strategy(c["strategy"]))
            a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
            a.hello(); b.hello()
            await flush()
            for i in range(3):
                a.update(a.tasks()[i], scaled(srv.weights, 1.1))
                await flush()
            b.update(b.tasks()[0], scaled(srv.weights, 0.9))
            await flush()
            for x in (a, b):
                self.assertEqual([t["seed"] for t in x.tasks()],
                                 [derive_seed(0, x.cid, k) for k in range(len(x.tasks()))], name)
                self.assertEqual([t["k"] for t in x.tasks()], list(range(len(x.tasks()))))


class TestFedBuffEngine(unittest.IsolatedAsyncioTestCase):
    async def test_buffer_equals_uniform_fedavg(self):
        """K_buf = number of clients, zero staleness, eta_g = 1: one flush == uniform FedAvg."""
        c = acfg("fedbuff", n_min=3, buffer_size=3, server_lr=1.0)
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, 100 * (i + 1)) for i in range(3)]
        for x in cl:
            x.hello()
        await flush()
        x0 = srv.weights
        rng = np.random.default_rng(1)
        ys = [OrderedDict((k, (v + rng.normal(0, 0.1, v.shape)).astype(np.float32)) for k, v in x0.items())
              for _ in cl]
        for x, y in zip(cl, ys):
            self.assertEqual(srv.version, 0)
            x.update(x.tasks()[0], y)
            await flush()
        self.assertEqual(srv.version, 1)
        avg = weighted_average([(1.0, y) for y in ys])
        for k in avg:
            np.testing.assert_allclose(srv.weights[k], avg[k], rtol=0, atol=1e-6)
        self.assertEqual(srv.commit_rows[0]["staleness"], [0, 0, 0])

    async def test_flush_every_K_with_staleness_scaling(self):
        c = acfg("fedbuff", n_min=3, buffer_size=2, server_lr=0.5)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b, d = (FakeClient(srv, i, 100) for i in range(3))
        for x in (a, b, d):
            x.hello()
        await flush()
        x0 = f64(srv.weights)
        ya, yb, yd, ya2 = (scaled(srv.weights, f) for f in (2.0, 3.0, -1.0, 0.5))
        a.update(a.tasks()[0], ya)                # buffer 1 (st 0); a gets a task at v0
        await flush()
        self.assertEqual(srv.version, 0)
        b.update(b.tasks()[0], yb)                # buffer 2 -> flush v1
        await flush()
        self.assertEqual(srv.version, 1)
        x1 = OrderedDict((k, (x0[k] + 0.5 * ((f64(ya)[k] - x0[k]) + (f64(yb)[k] - x0[k])) / 2).astype(np.float32))
                         for k in x0)
        for k in x1:
            np.testing.assert_array_equal(srv.weights[k], x1[k])
        d.update(d.tasks()[0], yd)                # base v0, now v1: staleness 1, scale 1/sqrt 2
        await flush()
        self.assertEqual(srv.version, 1)
        a.update(a.tasks()[1], ya2)               # a's 2nd task was built at v0 -> staleness 1
        await flush()
        self.assertEqual(srv.version, 2)
        s = 1 / math.sqrt(2)
        for k in x1:
            buf = s * (f64(yd)[k] - x0[k]) + s * (f64(ya2)[k] - x0[k])
            e = (x1[k].astype(np.float64) + 0.5 * buf / 2).astype(np.float32)
            np.testing.assert_array_equal(srv.weights[k], e)
        self.assertEqual([r["n_updates"] for r in srv.commit_rows], [2, 2])
        self.assertEqual(srv.commit_rows[1]["staleness"], [1, 1])
        self.assertEqual(srv.counters.get("rejected_stale", 0), 0)
        self.assertEqual(len(srv.strategy.base), 3)   # one x_tau per outstanding task

    async def test_cancelled_task_keeps_base_for_resend(self):
        """Phase 5: a disconnect keeps x_tau (bounded) so a re-sent update can be buffered;
        a rejected (expired/R1) task drops it."""
        c = acfg("fedbuff", n_min=2)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        await flush()
        srv.on_disconnect(1, b.token)
        self.assertEqual(set(srv.strategy.base), {a.tasks()[0]["task_id"], b.tasks()[0]["task_id"]})
        self.assertEqual(srv.strategy.kept, [b.tasks()[0]["task_id"]])


class TestDeferredEval(unittest.IsolatedAsyncioTestCase):
    async def test_skipped_version_evaluated_after_interval(self):
        c = acfg("fedasync", server={"eval_min_interval_s": 0.3})
        srv = Server(c, build_strategy(c["strategy"]), evaluator=lambda w: {"accuracy": 0.5, "loss": 1.0})
        a = FakeClient(srv, 0, 100)
        a.hello()
        await flush()
        for i in range(3):
            a.update(a.tasks()[i], scaled(srv.weights, 1.0))
            await flush()
        await asyncio.sleep(0.5)
        await asyncio.gather(*srv._eval_futs)
        self.assertEqual(sorted(r["version"] for r in srv.eval_rows), [0, 3])
        self.assertEqual(srv.counters["eval_skipped"], 3)
        srv.stop("test")
        await srv.finalize()


class TestAsyncTCP(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.shards = make_shards(self.tmp.name, 3)

    async def asyncTearDown(self):
        self.tmp.cleanup()

    def out(self, name):
        d = os.path.join(self.tmp.name, name)
        os.makedirs(d)
        return d

    async def test_fedasync_and_fedbuff_end_to_end(self):
        for name, kw, versions in (("fedasync", {}, 6), ("fedbuff", {"buffer_size": 2}, 3)):
            strat = {"name": name, "max_versions": versions, **kw,
                     "client": {"lr": 0.05, "batch_size": 16, "local_steps": 3}}
            summary, srv, _ = await run(self.out(name), self.shards, strat)
            self.assertEqual(summary["stop_reason"], "max_versions", name)
            self.assertEqual(srv.version, versions)
            n_acc = summary["counters"]["accepted"]
            self.assertEqual(sum(summary["metrics"]["accepted_by_client"].values()), n_acc)
            self.assertEqual(summary["metrics"]["staleness"]["n"], n_acc)
            if name == "fedbuff":
                self.assertGreaterEqual(n_acc, 2 * versions)
            else:
                self.assertEqual(n_acc, versions)


if __name__ == "__main__":
    unittest.main()


class TestFedAT(unittest.IsolatedAsyncioTestCase):
    def test_cross_tier_weights_and_tiers(self):
        from fl.strategies.fedat import cross_tier_weights, make_tiers
        self.assertEqual(cross_tier_weights([0, 0]), [])
        self.assertEqual(cross_tier_weights([3, 1]), [0.25, 0.75])            # Eq. 5, mirrored counts
        self.assertEqual(cross_tier_weights([5, 3, 2]), [0.2, 0.3, 0.5])
        self.assertEqual(make_tiers({0: 1.0, 1: 4.0, 2: 2.0, 3: 9.0}, 2), [[0, 2], [1, 3]])
        self.assertEqual(make_tiers({0: 1.0, 1: 4.0, 2: 2.0}, 2), [[0], [1, 2]])

    async def test_profile_tier_and_weighted_global(self):
        from fl.strategies.fedat import cross_tier_weights
        c = acfg("fedat", n_min=4, n_tiers=2, lam=0.0)
        srv = Server(c, build_strategy(c["strategy"]))
        cl = [FakeClient(srv, i, 100 * (i + 1)) for i in range(4)]
        for x in cl:
            x.hello()
        await flush()
        w0 = srv.weights
        # profiling: c0, c1 fast, c2, c3 slow (arrival order defines latency here)
        for i in (0, 1, 2, 3):
            cl[i].update(cl[i].tasks()[0], scaled(w0, 9.0))
            await asyncio.sleep(0.02)
        await flush()
        st = srv.strategy
        self.assertEqual(st.tiers, [[0, 1], [2, 3]])
        self.assertEqual(srv.version, 0)                     # profiling updates are not applied
        # fast tier finishes a round: counts [1, 0] -> weights [0, 1] -> global = w0 (slow tier model)
        y0, y1 = scaled(w0, 2.0), scaled(w0, 4.0)
        cl[0].update(cl[0].tasks()[1], y0)
        cl[1].update(cl[1].tasks()[1], y1)
        await flush()
        self.assertEqual(srv.version, 1)
        fast = weighted_average([(100.0, y0), (200.0, y1)])
        for k in w0:
            np.testing.assert_allclose(srv.weights[k], w0[k], rtol=1e-6)
        # slow tier: counts [1, 1] -> weights [0.5, 0.5]
        y2, y3 = scaled(w0, -1.0), scaled(w0, 3.0)
        cl[2].update(cl[2].tasks()[1], y2)
        cl[3].update(cl[3].tasks()[1], y3)
        await flush()
        self.assertEqual(srv.version, 2)
        slow = weighted_average([(300.0, y2), (400.0, y3)])
        for k in w0:
            np.testing.assert_allclose(srv.weights[k], 0.5 * fast[k] + 0.5 * slow[k], rtol=1e-5, atol=1e-6)
        # fast tier again (from the new global): counts [2, 1] -> weights [1/3, 2/3]
        self.assertEqual(cl[0].tasks()[2]["version"], 1)     # fast round 2 started from version 1
        y0b, y1b = scaled(w0, 1.0), scaled(w0, 1.0)
        cl[0].update(cl[0].tasks()[2], y0b)
        cl[1].update(cl[1].tasks()[2], y1b)
        await flush()
        self.assertEqual(st.counts, [2, 1])
        fast2 = weighted_average([(100.0, y0b), (200.0, y1b)])
        wts = cross_tier_weights([2, 1])
        for k in w0:
            np.testing.assert_allclose(srv.weights[k], wts[0] * fast2[k] + wts[1] * slow[k], rtol=1e-5, atol=1e-6)
        self.assertEqual(srv.commit_rows[-1]["staleness"] if "staleness" in srv.commit_rows[-1] else None, None)
        self.assertEqual(build_strategy({"name": "fedat"}).client_config(None, 0)["mu"], 0.4)
