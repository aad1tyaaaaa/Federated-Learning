"""Phase 3 methods: FedProx, SCAFFOLD, FedNova, fedavg_wait, and the run metrics.

Equivalence tests run the real engine in-process over TCP (tiny synthetic shards):
  FedProx(mu=0)                    == FedAvg                      bit-for-bit (CLAUDE.md rule 4)
  SCAFFOLD(controls frozen at 0)   == FedAvg(weighting=uniform)   bit-for-bit
  FedNova(equal K)                 == FedAvg                      up to float rounding
"""
import asyncio
import json
import os
import tempfile
import time
import unittest
from collections import OrderedDict

import numpy as np
import torch
import torch.nn.functional as F

from fl import metrics
from fl import protocol as P
from fl.client import Client
from fl.data import to_tensor_batch
from fl.models import build_model, get_weights
from fl.server import Server, serve_tcp
from fl.strategies import build_strategy
from fl.strategies.base import Task, Update
from fl.strategies.fedavg import weighted_average
from fl.strategies.scaffold import client_controls, state_hash, zeros_like
from fl.train import local_train, prox_grad_
from tests.test_e2e import evaluator, events, make_shards
from tests.test_server import FakeClient

PORT = [18300]


def port():
    PORT[0] += 1
    return PORT[0]


def strategy(name, rounds=3, **kw):
    s = {"name": name, "rounds": rounds, "fraction": 1.0, "min_clients": 2,
         "client": {"lr": 0.05, "batch_size": 16, "local_steps": 3}}
    client = kw.pop("client", {})
    s["client"].update(client)
    s.update(kw)
    return s


async def run(out, shards, strat, state_dirs=None, client_kw=None, during=None):
    """One in-process run. `during(srv, clients, tasks)` may disrupt clients mid-run."""
    p = port()
    cfg = {"seed": 0, "model": "mcmahan_cnn", "min_clients": len(shards), "out_dir": out,
           "strategy": strat, "max_wall_s": 100}
    srv = Server(cfg, build_strategy(strat), evaluator, out)
    st = asyncio.ensure_future(serve_tcp(srv, "127.0.0.1", p, grace_s=0.2))
    await asyncio.sleep(0.2)
    clients = [Client(f"127.0.0.1:{p}", i, s, "mcmahan_cnn",
                      state_dir=(state_dirs or {}).get(i), **(client_kw or {}).get(i, {}))
               for i, s in enumerate(shards)]
    tasks = [asyncio.ensure_future(c.run()) for c in clients]
    if during:
        await during(srv, clients, tasks, p)
    summary = await asyncio.wait_for(st, 120)
    await asyncio.wait_for(asyncio.gather(*tasks, return_exceptions=True), 10)
    return summary, srv, clients


def shards_unequal(d, sizes=(40, 64, 90)):
    rng = np.random.default_rng(0)
    paths = []
    for i, n in enumerate(sizes):
        p = os.path.join(d, f"u{i}.npz")
        np.savez(p, x=rng.integers(0, 256, (n, 28, 28), dtype=np.uint8), y=rng.integers(0, 10, n, dtype=np.uint8))
        paths.append(p)
    return paths


def same(a, b):
    return all(np.array_equal(a[k], b[k]) for k in a)


class TestEquivalence(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.shards = shards_unequal(self.tmp.name)

    async def asyncTearDown(self):
        self.tmp.cleanup()

    def out(self, name):
        d = os.path.join(self.tmp.name, name)
        os.makedirs(d)
        return d

    async def test_fedprox_mu0_is_fedavg_bit_for_bit(self):
        _, a, _ = await run(self.out("avg"), self.shards, strategy("fedavg"))
        _, b, _ = await run(self.out("prox0"), self.shards, strategy("fedprox", mu=0.0))
        _, c, _ = await run(self.out("prox1"), self.shards, strategy("fedprox", mu=1.0))
        self.assertEqual(a.version, 3)
        self.assertTrue(same(a.weights, b.weights))
        self.assertFalse(same(a.weights, c.weights))

    async def test_scaffold_frozen_is_uniform_fedavg_bit_for_bit(self):
        _, a, _ = await run(self.out("avgu"), self.shards, strategy("fedavg", weighting="uniform"))
        _, b, _ = await run(self.out("scf"), self.shards, strategy("scaffold", freeze_controls=True))
        _, c, _ = await run(self.out("avgs"), self.shards, strategy("fedavg"))
        self.assertTrue(same(a.weights, b.weights))
        self.assertFalse(same(a.weights, c.weights))  # shards differ in size, so the weighting matters

    async def test_fednova_equal_steps_is_fedavg(self):
        _, a, _ = await run(self.out("avg"), self.shards, strategy("fedavg"))
        _, b, _ = await run(self.out("nova"), self.shards, strategy("fednova"))
        for k in a.weights:
            np.testing.assert_allclose(b.weights[k], a.weights[k], rtol=0, atol=1e-6)


class TestFedProxLocal(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(1)
        self.x = rng.integers(0, 256, (40, 28, 28), dtype=np.uint8)
        self.y = rng.integers(0, 10, 40, dtype=np.uint8)

    def test_prox_gradient_hand_computed(self):
        w = torch.tensor([1.0, 2.0], requires_grad=True)
        w.grad = torch.tensor([0.1, 0.1])
        prox_grad_([w], [torch.tensor([0.5, 0.0])], mu=0.2)
        # g + mu (w - w_t) = [0.1 + 0.2*0.5, 0.1 + 0.2*2.0]
        np.testing.assert_allclose(w.grad.numpy(), [0.2, 0.5], rtol=0, atol=1e-7)

    def test_local_train_matches_proximal_objective(self):
        """local_train(mu) == SGD on the paper's objective F_k(w) + mu/2 ||w - w_t||^2 by autograd."""
        mu, cfg = 0.5, {"lr": 0.05, "batch_size": 8, "local_steps": 4}
        m1 = build_model("mcmahan_cnn", 0)
        m2 = build_model("mcmahan_cnn", 0)
        local_train(m1, self.x, self.y, dict(cfg, mu=mu), seed=7)
        rng = np.random.default_rng(7)
        torch.manual_seed(7)
        anchor = [p.detach().clone() for p in m2.parameters()]
        opt = torch.optim.SGD(m2.parameters(), lr=cfg["lr"])
        perm = rng.permutation(len(self.x))
        for s in range(4):
            idx = perm[s * 8:(s + 1) * 8]
            opt.zero_grad()
            loss = F.cross_entropy(m2(to_tensor_batch(self.x[idx])), torch.from_numpy(self.y[idx].astype(np.int64)))
            loss = loss + mu / 2 * sum(((p - a) ** 2).sum() for p, a in zip(m2.parameters(), anchor))
            loss.backward()
            opt.step()
        for p1, p2 in zip(m1.parameters(), m2.parameters()):
            np.testing.assert_allclose(p1.detach().numpy(), p2.detach().numpy(), rtol=0, atol=1e-6)

    def test_partial_work_budget(self):
        m = build_model("mcmahan_cnn", 0)
        st = local_train(m, self.x, self.y, {"lr": 0.05, "batch_size": 8, "local_steps": 100000,
                                             "time_budget_s": 0.3}, seed=0)
        self.assertTrue(st["stopped_early"])
        self.assertGreaterEqual(st["n_steps"], 1)
        self.assertLess(st["n_steps"], 100000)
        self.assertLess(st["t_train_s"], 0.3 + 0.5)  # stops before the next step after the budget
        st = local_train(m, self.x, self.y, {"lr": 0.05, "batch_size": 8, "local_steps": 3,
                                             "time_budget_s": 60}, seed=0)
        self.assertEqual((st["n_steps"], st["stopped_early"]), (3, False))
        st = local_train(m, self.x, self.y, {"lr": 0.05, "batch_size": 8, "local_steps": 3,
                                             "time_budget_s": 0.0}, seed=0)
        self.assertEqual(st["n_steps"], 1)  # at least one step

    def test_strategy_configs(self):
        s = build_strategy(strategy("fedprox", mu=0.01, partial_work=True, work_budget_s=2.5))
        cfg = s.client_config(None, 0)
        self.assertEqual((cfg["mu"], cfg["time_budget_s"], cfg["local_steps"]), (0.01, 2.5, 3))
        self.assertNotIn("mu", build_strategy(strategy("fedprox", mu=0)).client_config(None, 0))
        with self.assertRaises(ValueError):
            build_strategy(strategy("fedprox"))
        with self.assertRaises(ValueError):
            build_strategy(strategy("fedprox", mu=0.1, partial_work=True))
        self.assertNotIn("time_budget_s", build_strategy(strategy("fedavg")).client_config(None, 0))


class FakeSrv:
    def __init__(self, weights):
        self.weights, self.logs, self.version = weights, [], 0
        self.clients = {0: None, 1: None, 2: None, 3: None}
        import collections
        self.counters = collections.Counter()

    def log(self, ev, **kw):
        self.logs.append((ev, kw))


def upd(cid, weights, n=10, n_steps=3, extras=None, header=None):
    t = Task(task_id=cid, cid=cid, round=0, base_version=0, sent_at=0.0)
    h = {"n_samples": n, "n_steps": n_steps, **(header or {})}
    return Update(cid, t, h, weights, 0.0, 0, extras or {})


class TestScaffoldMath(unittest.TestCase):
    def test_client_controls_hand_computed(self):
        a = lambda *v: np.array(v, np.float32)
        x, y = {"w": a(1.0, 2.0)}, {"w": a(0.5, 1.0)}
        c, ci = {"w": a(0.1, 0.1)}, {"w": a(0.0, 0.2)}
        dc, new = client_controls(x, y, c, ci, K=2, lr=0.5)
        # c_i+ = c_i - c + (x - y)/(K lr) = [0 - .1 + .5, .2 - .1 + 1.0]; dc = c_i+ - c_i
        np.testing.assert_allclose(dc["w"], [0.4, 0.9], atol=1e-7)
        np.testing.assert_allclose(new["w"], [0.4, 1.1], atol=1e-7)

    def test_server_update_hand_computed(self):
        a = lambda *v: np.array(v, np.float32)
        s = build_strategy(strategy("scaffold", num_clients=4))
        srv = FakeSrv(OrderedDict(w=a(1.0, 1.0)))
        s._init(srv)
        s.num_clients = 4
        u0 = upd(0, OrderedDict(w=a(0.0, 2.0)), extras={"dc": {"w": a(0.4, 0.8)}})
        u1 = upd(1, OrderedDict(w=a(2.0, 4.0)), extras={"dc": {"w": a(0.0, 0.4)}})
        new = s.aggregate(srv, [u1, u0])
        np.testing.assert_allclose(new["w"], [1.0, 3.0])            # x + 1 * mean(dy)
        np.testing.assert_allclose(s.c["w"], [0.1, 0.3], atol=1e-7)  # 0 + (2/4) * mean(dc)
        s2 = build_strategy(strategy("scaffold", server_lr=0.5))
        s2._init(srv)
        s2.num_clients = 4
        np.testing.assert_allclose(s2.aggregate(srv, [u0, u1])["w"], [1.0, 2.0])  # x + .5 * [0, 2]

    def test_local_correction(self):
        """With a correction tensor each step uses g - c_i + c."""
        rng = np.random.default_rng(1)
        x = rng.integers(0, 256, (16, 28, 28), dtype=np.uint8)
        y = rng.integers(0, 10, 16, dtype=np.uint8)
        m1, m2 = build_model("mcmahan_cnn", 0), build_model("mcmahan_cnn", 0)
        corr = {k: np.full(v.shape, 0.01, np.float32) for k, v in get_weights(m1).items()}
        cfg = {"lr": 0.1, "batch_size": 16, "local_steps": 1}
        local_train(m1, x, y, cfg, 3, {"correction": corr})
        local_train(m2, x, y, cfg, 3)
        for (k, p1), p2 in zip(m1.named_parameters(), m2.parameters()):
            np.testing.assert_allclose(p1.detach().numpy(), p2.detach().numpy() - 0.1 * 0.01, atol=1e-6)

    def test_update_hash_mismatch_rejects_and_resyncs(self):
        s = build_strategy(strategy("scaffold"))
        srv = FakeSrv(OrderedDict(w=np.ones(2, np.float32)))
        good = state_hash(zeros_like(srv.weights))
        self.assertIsNone(s.validate(srv, upd(0, srv.weights, header={"state_hash": good})))
        self.assertEqual(s.validate(srv, upd(0, srv.weights, header={"state_hash": "bad"})), "control_mismatch")
        hdr, extras = s.task_payload(srv, Task(5, 0, 1, 0, 0.0))
        self.assertTrue(hdr["resync_state"])
        self.assertIn("ci/w", extras)
        self.assertIn("c/w", extras)
        hdr, extras = s.task_payload(srv, Task(6, 0, 1, 0, 0.0))  # once
        self.assertEqual(hdr, {})
        self.assertNotIn("ci/w", extras)


class TestScaffoldEngine(unittest.IsolatedAsyncioTestCase):
    """Control-variate consistency over real TCP."""

    async def asyncSetUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.shards = make_shards(self.tmp.name, 3)
        self.dirs = {i: os.path.join(self.tmp.name, f"state{i}") for i in range(3)}

    async def asyncTearDown(self):
        self.tmp.cleanup()

    def out(self, name):
        d = os.path.join(self.tmp.name, name)
        os.makedirs(d)
        return d

    def check_consistent(self, srv, clients):
        s = srv.strategy
        for c in clients:
            self.assertEqual(state_hash(c.ci), s.record_hash(srv, c.cid), f"client {c.cid}")
            with np.load(os.path.join(self.dirs[c.cid], f"client_{c.cid}_ci.npz")) as z:
                self.assertEqual(state_hash({k: z[k] for k in z.files}), state_hash(c.ci))
        # c = (1/N) sum_i c_i
        for k in s.c:
            np.testing.assert_allclose(s.c[k], sum(s.records[i][k] for i in s.records) / s.num_clients,
                                       atol=1e-5)

    async def test_run_traffic_and_consistency(self):
        out = self.out("run")
        summary, srv, clients = await run(out, self.shards, strategy("scaffold", rounds=3), self.dirs)
        self.assertEqual(srv.version, 3)
        self.check_consistent(srv, clients)
        self.assertGreater(float(np.abs(srv.strategy.c["c1.weight"]).sum()), 0)
        mb = srv.model_bytes
        tr = summary["traffic"]
        self.assertEqual(tr["extra_down"], 9 * mb)   # c with each of 9 tasks
        self.assertEqual(tr["extra_up"], 9 * mb)     # dc with each of 9 updates
        self.assertEqual(sum(v["extra_down"] for v in tr["per_client"].values()), 9 * mb)
        self.assertGreater(tr["bytes_down"], 18 * mb)
        self.assertEqual(summary["counters"].get("control_resyncs", 0), 0)

    async def test_rejected_update_is_discarded_on_both_sides(self):
        """A late (rejected) update: the client discards c_i+, the server never applied it."""
        out = self.out("late")

        def slow_c2(model, x, y, cfg, *a):
            # ignore the server's preemption (Phase 5) so that the late update is really sent
            time.sleep(4.0)
            return local_train(model, x, y, {k: v for k, v in cfg.items() if k != "_stop"}, *a)
        strat = strategy("scaffold", rounds=3, round_timeout_s=3.0)
        summary, srv, clients = await run(out, self.shards, strat, self.dirs, {2: {"train_fn": slow_c2}})
        ev = events(out)
        rej = [e for e in ev if e["ev"] == "update_rejected" and e["cid"] == 2]
        self.assertTrue(rej)
        self.assertTrue(all(e["reason"] == "late" for e in rej), [e["reason"] for e in rej])
        self.assertNotIn(2, srv.strategy.records)          # nothing of c2 was ever applied
        self.assertEqual(state_hash(clients[2].ci), state_hash(zeros_like(srv.weights)))
        self.assertEqual(summary["counters"].get("rejected_control_mismatch", 0), 0)
        self.check_consistent(srv, clients[:2])

    async def test_restart_keeps_state_and_stale_state_is_resynced(self):
        out = self.out("restart")

        async def during(srv, clients, tasks, p):
            # after round 1 commits: kill c1, restart it from its persisted state
            s = srv.strategy

            async def settled(i):  # last ACK processed: client and server agree on c_i
                while clients[i].outbox is not None or state_hash(clients[i].ci) != s.record_hash(srv, i):
                    await asyncio.sleep(0.002)

            while srv.version < 1:
                await asyncio.sleep(0.02)
            await settled(1)
            tasks[1].cancel()
            await asyncio.sleep(0.3)
            c = Client(f"127.0.0.1:{p}", 1, self.shards[1], "mcmahan_cnn", state_dir=self.dirs[1])
            clients[1] = c
            tasks[1] = asyncio.ensure_future(c.run())
            # c2: corrupt the persisted state and restart (as after a lost ACK): must be resynced
            while srv.version < 2:
                await asyncio.sleep(0.02)
            await settled(2)
            tasks[2].cancel()
            await asyncio.sleep(0.3)
            bad = {k: v + 1.0 for k, v in clients[2].ci.items()}
            np.savez(os.path.join(self.dirs[2], "client_2_ci.npz"), **bad)
            c = Client(f"127.0.0.1:{p}", 2, self.shards[2], "mcmahan_cnn", state_dir=self.dirs[2])
            clients[2] = c
            tasks[2] = asyncio.ensure_future(c.run())

        strat = strategy("scaffold", rounds=5)
        summary, srv, clients = await run(out, self.shards, strat, self.dirs, during=during)
        self.assertEqual(srv.version, 5)
        ev = events(out)
        mism = [e for e in ev if e["ev"] == "control_mismatch"]
        self.assertEqual([(e["cid"], e["at"]) for e in mism], [(2, "hello")])  # c1 restarted cleanly
        rs = [e for e in ev if e["ev"] == "control_resync"]
        self.assertEqual([e["cid"] for e in rs], [2])
        rejoins = [e for e in ev if e["ev"] == "join" and e["rejoin"]]
        self.assertEqual(sorted(e["cid"] for e in rejoins), [1, 2])
        self.check_consistent(srv, clients)

    async def test_lost_ack_resyncs(self):
        """The server accepts, the ACK never arrives, the client restarts: duplicate + resync."""
        out = self.out("lostack")

        async def during(srv, clients, tasks, p):
            while srv.version < 1:
                await asyncio.sleep(0.01)
            # drop c0's next ACK: kill the client right after the server accepted its update
            while True:
                t = [x for x in srv.tasks.values() if x.cid == 0 and x.round == 1]
                if t and t[0].state == "done":
                    break
                await asyncio.sleep(0.001)
            tasks[0].cancel()
            await asyncio.sleep(0.2)
            c2 = Client(f"127.0.0.1:{p}", 0, self.shards[0], "mcmahan_cnn", state_dir=self.dirs[0])
            clients[0] = c2
            tasks[0] = asyncio.ensure_future(c2.run())

        summary, srv, clients = await run(out, self.shards, strategy("scaffold", rounds=4), self.dirs,
                                          during=during)
        ev = events(out)
        self.assertEqual(srv.version, 4)
        self.check_consistent(srv, clients)
        # whether the ACK beat the kill is timing-dependent; if it did not, a resync happened
        mism = [e for e in ev if e["ev"] == "control_mismatch"]
        self.assertTrue(all(e["cid"] == 0 for e in mism))
        self.assertEqual(len(mism), summary["counters"].get("control_resyncs", 0))


class TestFedNova(unittest.TestCase):
    def test_equal_steps_equals_fedavg_and_unequal_differs(self):
        rng = np.random.default_rng(0)
        x = OrderedDict(w=rng.normal(size=5).astype(np.float32))
        ys = [OrderedDict(w=rng.normal(size=5).astype(np.float32)) for _ in range(3)]
        srv = FakeSrv(x)
        nova, avg = build_strategy(strategy("fednova")), build_strategy(strategy("fedavg"))
        ups = [upd(i, ys[i], n=10 * (i + 1), n_steps=5) for i in range(3)]
        np.testing.assert_allclose(nova.aggregate(srv, ups)["w"], avg.aggregate(srv, ups)["w"], atol=1e-6)
        ups = [upd(i, ys[i], n=10 * (i + 1), n_steps=s) for i, s in enumerate([1, 2, 8])]
        got = nova.aggregate(srv, ups)["w"]
        p = np.array([10, 20, 30]) / 60
        tau = np.array([1, 2, 8])
        d = sum(p[i] * (x["w"].astype(np.float64) - ys[i]["w"]) / tau[i] for i in range(3))
        np.testing.assert_allclose(got, x["w"] - (p @ tau) * d, atol=1e-6)
        self.assertGreater(np.abs(got - avg.aggregate(srv, ups)["w"]).max(), 1e-3)
        self.assertEqual(nova.round_info(srv)["tau"], {0: 1, 1: 2, 2: 8})


class TestFedAvgVariants(unittest.TestCase):
    def test_wait_has_no_timeout(self):
        s = build_strategy(strategy("fedavg_wait"))
        self.assertIsNone(s.round_timeout_s)
        with self.assertRaises(ValueError):
            build_strategy(strategy("fedavg_wait", round_timeout_s=30))
        with self.assertRaises(ValueError):
            build_strategy(strategy("fedavg", weighting="other"))

    def test_uniform_weighting(self):
        a = OrderedDict(w=np.array([0.0], np.float32))
        b = OrderedDict(w=np.array([4.0], np.float32))
        srv = FakeSrv(a)
        u = [upd(0, a, n=10), upd(1, b, n=30)]
        self.assertEqual(build_strategy(strategy("fedavg")).aggregate(srv, u)["w"][0], 3.0)
        self.assertEqual(build_strategy(strategy("fedavg", weighting="uniform")).aggregate(srv, u)["w"][0], 2.0)


class TestWaitEngine(unittest.IsolatedAsyncioTestCase):
    async def test_waits_for_slow_client(self):
        with tempfile.TemporaryDirectory() as d:
            shards = make_shards(d, 2)
            out = os.path.join(d, "o")
            os.makedirs(out)

            def slow(*a):
                time.sleep(1.0)
                return local_train(*a)
            summary, srv, _ = await run(out, shards, strategy("fedavg_wait", rounds=2),
                                        client_kw={1: {"train_fn": slow}})
            self.assertEqual(summary["counters"]["accepted"], 4)
            self.assertNotIn("expired", summary["counters"])
            commits = [e for e in events(out) if e["ev"] == "commit"]
            self.assertEqual([c["n_updates"] for c in commits], [2, 2])
            self.assertTrue(all(c["round_s"] >= 1.0 for c in commits))


class TestServerExtras(unittest.IsolatedAsyncioTestCase):
    async def test_missing_or_bad_extras_rejected(self):
        c = {"seed": 0, "model": "mcmahan_cnn", "min_clients": 2,
             "strategy": strategy("scaffold", rounds=2)}
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 10), FakeClient(srv, 1, 10)
        a.hello(); b.hello()
        for _ in range(5):
            await asyncio.sleep(0)
        t = a.tasks()[0]
        self.assertTrue(any(k.startswith("c/") for k in a.inbox[0][1]))
        a.update(t, dict(srv.weights))  # no dc
        for _ in range(5):
            await asyncio.sleep(0)
        self.assertEqual(a.replies()[-1]["reason"], "bad_shape")
        bt = b.tasks()[0]
        dc = {f"dc/{k}": np.full_like(v, np.nan) for k, v in srv.weights.items()}
        b.update(bt, {**srv.weights, **dc})
        for _ in range(5):
            await asyncio.sleep(0)
        self.assertEqual(b.replies()[-1]["reason"], "non_finite")


class TestMetrics(unittest.TestCase):
    def test_area_and_target(self):
        rows = [{"version": 0, "t_commit_s": 0, "accuracy": 0.1}, {"version": 1, "t_commit_s": 10, "accuracy": 0.5},
                {"version": 2, "t_commit_s": 30, "accuracy": 0.7}]
        # 0.1*10 + 0.5*20 + 0.7*(40-30) = 18 over a 40 s budget
        self.assertAlmostEqual(metrics.acc_time_area(rows, 40), 18 / 40)
        # budget shorter than the run: 0.1*10 + 0.5*10
        self.assertAlmostEqual(metrics.acc_time_area(rows, 20), 6 / 20)
        self.assertEqual(metrics.time_to_target(rows, 0.5)["t_s"], 10)
        self.assertEqual(metrics.time_to_target(rows, 0.9), {"target": 0.9, "t_s": None, "censored": True})

    def test_achieved_slowdown(self):
        rows = [{"cid": 0, "compute_s": 1.0, "n_steps": 10}, {"cid": 1, "compute_s": 1.1, "n_steps": 10},
                {"cid": 2, "compute_s": 4.2, "n_steps": 10}, {"cid": 2, "compute_s": 4.0, "n_steps": 10}]
        out = metrics.achieved_slowdown(rows, {0: 1, 1: 1, 2: 4})
        self.assertAlmostEqual(out["2"]["achieved"], 410 / 105, places=3)
        self.assertEqual(out["2"]["target"], 4.0)


if __name__ == "__main__":
    unittest.main()
