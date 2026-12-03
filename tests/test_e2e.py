"""In-process end-to-end: real TCP on localhost, real clients, tiny synthetic shards.

Outages are emulated in-process: a TCP proxy that stops forwarding in both directions
(like 100 % loss: bytes stall, nothing errors) stands in for a netem blackhole, and
cancelling a client's coroutine and starting a fresh one stands in for kill + restart.
The real tc/docker path is exercised by the orchestrator runs (see PROGRESS.md, Phase 2).
"""
import asyncio
import json
import os
import tempfile
import time
import unittest

import numpy as np
import torch

from fl.client import Client, run_client
from fl.server import Server, serve_tcp
from fl.strategies import build_strategy
from fl.train import local_train


def make_shards(d, k, n=64):
    rng = np.random.default_rng(0)
    paths = []
    for i in range(k):
        p = os.path.join(d, f"c{i}.npz")
        np.savez(p, x=rng.integers(0, 256, (n, 28, 28), dtype=np.uint8),
                 y=rng.integers(0, 10, n, dtype=np.uint8))
        paths.append(p)
    return paths


def evaluator(weights):
    return {"accuracy": 0.0, "loss": float(sum(float(np.abs(v).sum()) for v in weights.values()))}


def server_cfg(out, n, rounds, **extra):
    strategy = {"name": "fedavg", "rounds": rounds, "fraction": 1.0, "min_clients": 2,
                "client": {"lr": 0.05, "batch_size": 16, "local_steps": 2}}
    strategy.update(extra.pop("strategy", {}))
    return {"seed": 0, "model": "mcmahan_cnn", "min_clients": n, "out_dir": out,
            "strategy": strategy, **extra}


def slow(delay):
    def fn(*a):
        time.sleep(delay)
        return local_train(*a)
    return fn


def events(out):
    with open(f"{out}/events.jsonl") as f:
        return [json.loads(l) for l in f]


async def run_once(out, shards, port, rounds=3):
    cfg = server_cfg(out, len(shards), rounds)
    srv = Server(cfg, build_strategy(cfg["strategy"]), evaluator, out)
    server_task = asyncio.ensure_future(serve_tcp(srv, "127.0.0.1", port, grace_s=0.2))
    await asyncio.sleep(0.2)
    clients = [asyncio.ensure_future(run_client(f"127.0.0.1:{port}", i, p, "mcmahan_cnn"))
               for i, p in enumerate(shards)]
    summary = await asyncio.wait_for(server_task, 120)
    await asyncio.wait_for(asyncio.gather(*clients), 10)
    return summary, srv.weights


class Proxy:
    """Forwards TCP to the server. While `blackhole` is set it forwards nothing in either
    direction and propagates no close (the far end must notice by itself, as with 100 %
    loss); new connections are held, not forwarded."""

    def __init__(self, upstream_port):
        self.up = upstream_port
        self.blackhole = False

    async def _wait_open(self):
        while self.blackhole:
            await asyncio.sleep(0.02)

    async def handle(self, cr, cw):
        await self._wait_open()
        try:
            ur, uw = await asyncio.open_connection("127.0.0.1", self.up)
        except OSError:
            cw.transport.abort()
            return

        async def pipe(r, w, other):
            try:
                while True:
                    data = await r.read(65536)
                    if not data:
                        break
                    await self._wait_open()
                    w.write(data)
                    await w.drain()
            except (ConnectionError, OSError):
                pass
            await self._wait_open()
            for x in (w, other):
                x.transport.abort()

        await asyncio.gather(pipe(cr, uw, cw), pipe(ur, cw, uw))

    async def start(self, port):
        self.srv = await asyncio.start_server(self.handle, "127.0.0.1", port)


class TestEndToEnd(unittest.TestCase):
    def test_fedavg_three_clients_deterministic(self):
        torch.set_num_threads(1)
        with tempfile.TemporaryDirectory() as d:
            shards = make_shards(d, 3)
            os.makedirs(f"{d}/a"); os.makedirs(f"{d}/b")
            s1, w1 = asyncio.run(run_once(f"{d}/a", shards, 17601))
            s2, w2 = asyncio.run(run_once(f"{d}/b", shards, 17602))
            self.assertEqual(s1["stop_reason"], "rounds_done")
            self.assertEqual(s1["versions"], 3)
            self.assertEqual(s1["counters"]["accepted"], 9)
            self.assertNotIn("rejected_late", s1["counters"])
            # every TASK carries the full model: traffic accounting must not lose sends
            self.assertGreaterEqual(s1["bytes_sent"], 9 * s1["model_bytes"])
            self.assertGreaterEqual(s1["bytes_recv"], 9 * s1["model_bytes"])
            for k in w1:  # same seed -> bit-identical global model
                np.testing.assert_array_equal(w1[k], w2[k])
            evs = [e["ev"] for e in events(f"{d}/a")]
            self.assertEqual(evs.count("commit"), 3)
            self.assertTrue(os.path.exists(f"{d}/a/eval.csv"))
            # per-task timing breakdown is present for every client
            self.assertEqual(sorted(s1["timing"]["clients"]), ["0", "1", "2"])
            for c in s1["timing"]["clients"].values():
                for k in ("download_s", "compute_s", "upload_s"):
                    self.assertGreaterEqual(c[k]["median"], 0.0)

    def test_blackholed_client_rejoins_and_trains_on_newest_model(self):
        """2e: c2 goes dark mid-training. Both ends notice via heartbeat timeout; the round
        goes on without it. When the link returns, c2 reconnects, its pre-outage update is
        rejected as stale, and it then trains on the newest model."""
        torch.set_num_threads(1)

        async def scenario(d, shards):
            cfg = server_cfg(d, 3, 10, hb_interval_s=0.1, hb_timeout_s=0.8)
            srv = Server(cfg, build_strategy(cfg["strategy"]), evaluator, d)
            st = asyncio.ensure_future(serve_tcp(srv, "127.0.0.1", 17611, grace_s=0.2))
            proxy = Proxy(17611)
            await proxy.start(17612)
            await asyncio.sleep(0.2)
            first = {"done": False}

            def c2_train(*a):
                if not first["done"]:
                    first["done"] = True
                    proxy.blackhole = True          # link dies while c2 trains task 0
                    time.sleep(0.3)
                return local_train(*a)

            kw = dict(hb_interval_s=0.1, hb_timeout_s=0.8, retry_s=0.2, max_retry_s=0.2,
                      connect_timeout_s=0.5)
            cl = [asyncio.ensure_future(run_client("127.0.0.1:17611", i, shards[i], "mcmahan_cnn",
                                                   train_fn=slow(0.3), **kw)) for i in (0, 1)]
            cl.append(asyncio.ensure_future(run_client("127.0.0.1:17612", 2, shards[2], "mcmahan_cnn",
                                                       train_fn=c2_train, **kw)))
            while not proxy.blackhole:
                await asyncio.sleep(0.02)
            await asyncio.sleep(2.0)
            proxy.blackhole = False
            summary = await asyncio.wait_for(st, 60)
            await asyncio.wait_for(asyncio.gather(*cl), 10)
            return srv, summary

        with tempfile.TemporaryDirectory() as d:
            shards = make_shards(d, 3)
            srv, summary = asyncio.run(scenario(d, shards))
            ev = events(d)
            self.assertEqual(summary["stop_reason"], "rounds_done")
            self.assertIn({"cid": 2, "reason": "hb_timeout"},
                          [{"cid": e.get("cid"), "reason": e.get("reason")} for e in ev if e["ev"] == "leave"])
            rej = [e for e in ev if e["ev"] == "update_rejected" and e["cid"] == 2]
            self.assertEqual([(e["reason"], e["round"], e["base_version"]) for e in rej], [("stale", 0, 0)])
            self.assertTrue(any(e["ev"] == "join" and e["cid"] == 2 and e["rejoin"] for e in ev))
            acc2 = [e for e in ev if e["ev"] == "update_accepted" and e["cid"] == 2]
            self.assertTrue(acc2, "c2 never contributed after the blackhole")
            # it trained on the newest model: base version = the global version at the time
            self.assertTrue(all(e["base_version"] == e["version"] and e["base_version"] >= 1 for e in acc2))
            self.assertGreaterEqual(summary["versions"], 9)

    def test_crashed_client_restarts_and_rejoins(self):
        torch.set_num_threads(1)

        async def scenario(d, shards):
            cfg = server_cfg(d, 3, 8, hb_interval_s=0.1, hb_timeout_s=0.8)
            srv = Server(cfg, build_strategy(cfg["strategy"]), evaluator, d)
            st = asyncio.ensure_future(serve_tcp(srv, "127.0.0.1", 17621, grace_s=0.2))
            await asyncio.sleep(0.2)
            kw = dict(hb_interval_s=0.1, hb_timeout_s=0.8, retry_s=0.2, connect_timeout_s=0.5)
            cl = [asyncio.ensure_future(run_client("127.0.0.1:17621", i, shards[i], "mcmahan_cnn",
                                                   train_fn=slow(0.3), **kw)) for i in range(3)]
            while srv.counters["dispatched"] < 3:
                await asyncio.sleep(0.02)
            await asyncio.sleep(0.1)
            cl[2].cancel()                           # "kill": process and its sockets vanish
            await asyncio.sleep(0.5)
            cl[2] = asyncio.ensure_future(Client("127.0.0.1:17621", 2, shards[2], "mcmahan_cnn",
                                                 train_fn=slow(0.3), **kw).run())   # "restart"
            summary = await asyncio.wait_for(st, 60)
            await asyncio.wait_for(asyncio.gather(*cl), 10)
            return summary

        with tempfile.TemporaryDirectory() as d:
            shards = make_shards(d, 3)
            summary = asyncio.run(scenario(d, shards))
            ev = events(d)
            self.assertEqual(summary["stop_reason"], "rounds_done")
            self.assertTrue(any(e["ev"] == "task_cancelled" and e["cid"] == 2 and e["round"] == 0 for e in ev))
            self.assertTrue(any(e["ev"] == "join" and e["cid"] == 2 and e["rejoin"] for e in ev))
            self.assertTrue(any(e["ev"] == "update_accepted" and e["cid"] == 2 and e["round"] > 0 for e in ev))
            self.assertEqual(summary["counters"]["rejoins"], 1)


if __name__ == "__main__":
    unittest.main()
