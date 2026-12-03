"""Batch runner: order, overrides, resume, and the ledger (runs are faked)."""
import json
import os
import tempfile
import unittest
from unittest import mock

from emu import batch as B

BATCH = {"name": "t", "order_seed": 3,
         "cells": [{"id": "a", "config": "configs/phase2_stable_mild_a0.5.toml", "seeds": [0, 1]},
                   {"id": "b", "config": "configs/phase2_stable_mild_a0.5.toml", "seeds": [0],
                    "group": "g", "set": {"strategy.name": "fedprox", "strategy.mu": 0.01,
                                          "scenario.alpha": 0.1}}]}


class TestBatch(unittest.TestCase):
    def test_expand_is_seeded_and_complete(self):
        a, b = B.expand(BATCH), B.expand(BATCH)
        self.assertEqual(a, b)
        self.assertEqual(sorted((c["cell"], c["seed"]) for c in a), [("a", 0), ("a", 1), ("b", 0)])
        other = B.expand(dict(BATCH, order_seed=4))
        self.assertEqual(sorted(map(str, other)), sorted(map(str, a)))
        with self.assertRaises(ValueError):
            B.expand({"cells": [BATCH["cells"][0], BATCH["cells"][0]]})

    def test_overrides(self):
        cell = [c for c in B.expand(BATCH) if c["cell"] == "b"][0]
        cfg = B.resolve(cell, "t")
        self.assertEqual((cfg["strategy"]["name"], cfg["strategy"]["mu"], cfg["scenario"]["alpha"]),
                         ("fedprox", 0.01, 0.1))
        self.assertEqual((cfg["name"], cfg["seed"]), ("t_b", 0))
        self.assertEqual(cfg["strategy"]["client"]["local_steps"], 50)  # untouched keys kept

    def test_frozen_reference(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(B, "REPO", d):
            os.makedirs(os.path.join(d, "configs"))
            with open(os.path.join(d, "configs", "frozen.toml"), "w") as f:
                f.write("[fedprox]\nmu = 0.01\n")
            with open(os.path.join(d, "configs", "base.toml"), "w") as f:
                f.write('name = "x"\n[strategy]\nname = "fedavg"\n')
            cfg = B.resolve({"cell": "p", "seed": 0, "config": "configs/base.toml",
                             "set": {"strategy.name": "fedprox", "strategy.mu": "@frozen:fedprox.mu"}}, "b")
            self.assertEqual(cfg["strategy"], {"name": "fedprox", "mu": 0.01})

    def test_resume_and_failed_rows_stay(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(B, "REPO", d):
            os.makedirs(os.path.join(d, "configs"))
            src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               "configs", "phase2_stable_mild_a0.5.toml")
            with open(src, "rb") as f, open(os.path.join(d, "configs", "phase2_stable_mild_a0.5.toml"), "wb") as g:
                g.write(f.read())
            bpath = os.path.join(d, "b.toml")
            with open(bpath, "w") as f:
                f.write('name = "t"\norder_seed = 3\n[[cells]]\nid = "a"\n'
                        'config = "configs/phase2_stable_mild_a0.5.toml"\nseeds = [0, 1]\n')
            calls = []

            def fake_run(cell, name, args, out_dir):
                calls.append((cell["cell"], cell["seed"]))
                if cell["seed"] == 1 and len(calls) <= 2:
                    return "failed", "", "boom"
                rid = f"run_{cell['seed']}_{len(calls)}"
                os.makedirs(os.path.join(d, "results", rid))
                with open(os.path.join(d, "results", rid, "summary.json"), "w") as f:
                    json.dump({"eval_set": "val", "final_accuracy": 0.5, "t_end_s": 10, "versions": 3,
                               "strategy": {"name": "fedavg"},
                               "metrics": {"acc_time_area": 0.4, "time_budget_s": 20}}, f)
                return "done", rid, ""

            with mock.patch.object(B, "run_cell", fake_run), mock.patch.object(B, "report", lambda *a: ""), \
                    mock.patch("sys.argv", ["batch", bpath]):
                with self.assertRaises(SystemExit) as e:
                    B.main()
                self.assertEqual(e.exception.code, 1)       # seed 1 failed
                with self.assertRaises(SystemExit) as e:
                    B.main()                                  # resume: only seed 1 again
                self.assertEqual(e.exception.code, 0)
            self.assertEqual(sorted(calls[:2]), [("a", 0), ("a", 1)])
            self.assertEqual(calls[2:], [("a", 1)])
            rows = B.read_ledger(os.path.join(d, "results", "batches", "t", "ledger.csv"))
            self.assertEqual([(r["seed"], r["attempt"], r["status"]) for r in rows if r["seed"] == "1"],
                             [("1", "1", "failed"), ("1", "2", "done")])
            self.assertEqual({r["acc_time_area"] for r in rows if r["status"] == "done"}, {"0.4"})


class TestFreeze(unittest.TestCase):
    def test_select_mu_ties_go_to_smaller(self):
        from emu import freeze

        def row(mu, area):
            return {"strategy": "fedprox", "acc_time_area": str(area), "final_val_acc": "0.7", "versions": "10",
                    "run_id": f"r{mu}", "cfg": {"strategy": {"mu": mu}}}
        mu, grid = freeze.select_mu([row(1.0, 0.50), row(0.1, 0.6005), row(0.01, 0.5990), row(0.001, 0.590)])
        self.assertEqual(mu, 0.01)               # within 0.002 of the best (0.6005) and smaller
        self.assertEqual([g["chosen"] for g in grid], [False, True, False, False])
        mu, _ = freeze.select_mu([row(0.1, 0.61), row(0.01, 0.60)])
        self.assertEqual(mu, 0.1)


if __name__ == "__main__":
    unittest.main()
