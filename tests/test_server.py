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
             "n_samples": self.n, "n_steps": 1, "train_loss": 0.0, "t_train_s": 0.0}
        self.srv.on_message(self.cid, h, weights, 100, self.token)

    def replies(self):
        return [h for h, _ in self.inbox if h["type"] in (P.ACK, P.REJECT)]


def cfg(**strategy):
    s = {"name": "fedavg", "rounds": 2, "fraction": 1.0}
    s.update(strategy)
    return {"seed": 0, "model": "mcmahan_cnn", "min_clients": 2, "strategy": s}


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
        self.c0.update(t0, w, base_version=5)                     # claims wrong base
        bad = OrderedDict(list(w.items())[:-1])
        self.c0.update(t0, bad)                                   # missing tensor
        self.c0.update(t0, w)                                     # accepted
        self.c0.update(t0, w)                                     # duplicate
        await self.flush()
        reasons = [h.get("reason") for h in self.c0.replies() if h["type"] == P.REJECT]
        self.assertEqual(reasons, ["unknown_task", "wrong_client", "version_mismatch", "bad_shape", "duplicate"])
        self.assertEqual(self.srv.counters["accepted"], 1)

    async def test_deadline_late_and_partial_round(self):
        c = cfg(round_deadline_s=0.05)
        srv = Server(c, build_strategy(c["strategy"]))
        a, b = FakeClient(srv, 0, 100), FakeClient(srv, 1, 100)
        a.hello(); b.hello()
        await self.flush()
        ta, tb = a.tasks()[0], b.tasks()[0]
        a.update(ta, srv.weights)
        await asyncio.sleep(0.1)  # b misses the deadline
        self.assertEqual(srv.version, 1)  # aggregated over a only
        b.update(tb, srv.weights)
        await self.flush()
        self.assertEqual([h["reason"] for h in b.replies() if h["type"] == P.REJECT], ["late"])
        self.assertEqual(srv.counters["expired"], 1)

    async def test_disconnect_cancels_task(self):
        self.c0.hello(); self.c1.hello()
        await self.flush()
        self.c0.update(self.c0.tasks()[0], self.srv.weights)
        self.srv.on_disconnect(1, self.c1.token)
        await self.flush()
        self.assertEqual(self.srv.version, 1)
        self.assertEqual(self.srv.counters["cancelled"], 1)
        self.assertEqual(len(self.c1.tasks()), 1)  # not selected again while disconnected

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
