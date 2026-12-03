"""In-process end-to-end: real TCP on localhost, real clients, tiny synthetic shards."""
import asyncio
import json
import os
import tempfile
import unittest

import numpy as np
import torch

from fl.client import run_client
from fl.server import Server, serve_tcp
from fl.strategies import build_strategy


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


async def run_once(out, shards, port, rounds=3):
    cfg = {"seed": 0, "model": "mcmahan_cnn", "min_clients": len(shards), "out_dir": out,
           "strategy": {"name": "fedavg", "rounds": rounds, "fraction": 1.0,
                        "client": {"lr": 0.05, "batch_size": 16, "local_steps": 2}}}
    srv = Server(cfg, build_strategy(cfg["strategy"]), evaluator, out)
    server_task = asyncio.ensure_future(serve_tcp(srv, "127.0.0.1", port, grace_s=0.2))
    await asyncio.sleep(0.2)
    clients = [asyncio.ensure_future(run_client(f"127.0.0.1:{port}", i, p, "mcmahan_cnn"))
               for i, p in enumerate(shards)]
    summary = await asyncio.wait_for(server_task, 120)
    await asyncio.wait_for(asyncio.gather(*clients), 10)
    return summary, srv.weights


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
            evs = [json.loads(l)["ev"] for l in open(f"{d}/a/events.jsonl")]
            self.assertEqual(evs.count("commit"), 3)
            self.assertTrue(os.path.exists(f"{d}/a/eval.csv"))


if __name__ == "__main__":
    unittest.main()
