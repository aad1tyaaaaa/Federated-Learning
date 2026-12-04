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
                    B.main()                                  # seed 1 fails, retry pass succeeds
                self.assertEqual(e.exception.code, 0)
                with self.assertRaises(SystemExit) as e:
                    B.main()                                  # resume: nothing left
                self.assertEqual(e.exception.code, 0)
            self.assertEqual(sorted(calls[:2]), [("a", 0), ("a", 1)])
            self.assertEqual(calls[2:], [("a", 1)])
            rows = B.read_ledger(os.path.join(d, "results", "batches", "t", "ledger.csv"))
            self.assertEqual([(r["seed"], r["attempt"], r["status"]) for r in rows if r["seed"] == "1"],
                             [("1", "1", "failed"), ("1", "2", "done")])
            self.assertEqual({r["acc_time_area"] for r in rows if r["status"] == "done"}, {"0.4"})


class TestInterference(unittest.TestCase):
    def test_invalid_runs_are_kept_and_retried(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(B, "REPO", d):
            os.makedirs(os.path.join(d, "configs"))
            src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                               "configs", "phase2_stable_mild_a0.5.toml")
            with open(src, "rb") as f, open(os.path.join(d, "configs", "c.toml"), "wb") as g:
                g.write(f.read())
            bpath = os.path.join(d, "b.toml")
            with open(bpath, "w") as f:
                f.write('name = "t"\nmax_host_cpu = 1.0\nmax_attempts = 3\n'
                        '[[cells]]\nid = "a"\nconfig = "configs/c.toml"\n')
            loads = iter([1.6, 0.5, 0.4])  # first attempt disturbed, then clean

            def fake_run(cell, name, args, out_dir):
                rid = f"run{len(os.listdir(os.path.join(d, 'results'))) if os.path.exists(os.path.join(d, 'results')) else 0}"
                os.makedirs(os.path.join(d, "results", rid))
                with open(os.path.join(d, "results", rid, "summary.json"), "w") as f:
                    json.dump({"eval_set": "val", "final_accuracy": 0.5, "metrics": {"acc_time_area": 0.4}}, f)
                with open(os.path.join(d, "results", rid, "manifest.json"), "w") as f:
                    json.dump({"label": "DEV", "host_interference": {"other_cpu_cores_mean": next(loads)}}, f)
                return "done", rid, ""

            ledger = os.path.join(d, "results", "batches", "t", "ledger.csv")
            with mock.patch.object(B, "run_cell", fake_run), mock.patch.object(B, "report", lambda *a: ""):
                with mock.patch("sys.argv", ["batch", bpath]), self.assertRaises(SystemExit) as e:
                    B.main()
                self.assertEqual(e.exception.code, 0)
                rows = B.read_ledger(ledger)
                self.assertEqual([r["status"] for r in rows], ["invalid", "done"])
                self.assertIn("host interference 1.6", rows[0]["error"])
                # by hand: invalidate the good one -> runs again (third attempt)
                with mock.patch("sys.argv", ["batch", bpath, "--invalidate", "a:0=compute 2x"]), \
                        self.assertRaises(SystemExit):
                    B.main()
            rows = B.read_ledger(ledger)
            self.assertEqual([r["status"] for r in rows], ["invalid", "invalid", "done"])
            self.assertEqual(rows[1]["error"], "invalidated: compute 2x")


class TestQCRerunOnce(unittest.TestCase):
    """Planner, Phase 5.5: a QC-flagged run is rerun once; flagged again -> kept and reported."""

    def run_batch(self, d, flags, extra=""):
        os.makedirs(os.path.join(d, "configs"), exist_ok=True)
        src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "configs", "phase2_stable_mild_a0.5.toml")
        with open(src, "rb") as f, open(os.path.join(d, "configs", "c.toml"), "wb") as g:
            g.write(f.read())
        bpath = os.path.join(d, "b.toml")
        with open(bpath, "w") as f:
            f.write(f'name = "t"\nqc_rerun_once = true\n{extra}[[cells]]\nid = "a"\nconfig = "configs/c.toml"\n')
        it = iter(flags)

        def fake_run(cell, name, args, out_dir):
            n = len(os.listdir(os.path.join(d, "results"))) if os.path.exists(os.path.join(d, "results")) else 0
            rid = f"run{n}"
            os.makedirs(os.path.join(d, "results", rid))
            with open(os.path.join(d, "results", rid, "summary.json"), "w") as f:
                json.dump({"eval_set": "val", "final_accuracy": 0.5, "metrics": {"acc_time_area": 0.4}}, f)
            with open(os.path.join(d, "results", rid, "manifest.json"), "w") as f:
                json.dump({"label": "DEV", "host_interference": {"other_cpu_cores_mean": 0.3}}, f)
            return "done", rid, ""

        def fake_qc(run_id, pct):
            return {"qc": FLAG if flagged.get(run_id) else "ok", "slow_rounds": ""}

        FLAG = "host-disturbed: 5/20 rounds > 1.07x own p25 round"
        flagged = {}
        orig = fake_run

        def run_and_flag(*a):
            st, rid, err = orig(*a)
            flagged[rid] = next(it)
            return st, rid, err
        with mock.patch.object(B, "run_cell", run_and_flag), mock.patch.object(B, "qc", fake_qc), \
                mock.patch.object(B, "report", lambda *a: ""), mock.patch("sys.argv", ["batch", bpath]), \
                self.assertRaises(SystemExit) as e:
            B.main()
        self.assertEqual(e.exception.code, 0)
        return B.read_ledger(os.path.join(d, "results", "batches", "t", "ledger.csv"))

    def test_flagged_then_clean(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(B, "REPO", d):
            rows = self.run_batch(d, [True, False])
        self.assertEqual([r["status"] for r in rows], ["qc_flagged", "done"])
        self.assertEqual(rows[1]["qc"], "ok")

    def test_flagged_twice_is_kept_never_loops(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(B, "REPO", d):
            rows = self.run_batch(d, [True, True, True, True], extra="max_attempts = 1\n")
        self.assertEqual([r["status"] for r in rows], ["qc_flagged", "done"])   # rerun not blocked by max_attempts
        self.assertTrue(rows[1]["qc"].endswith("(kept: flagged again after one rerun)"))


class TestSlowRoundQC(unittest.TestCase):
    def test_flags_runs_with_many_slow_rounds(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(B, "REPO", d):
            def run(name, rounds):
                os.makedirs(os.path.join(d, "results", name))
                with open(os.path.join(d, "results", name, "events.jsonl"), "w") as f:
                    for r in rounds:
                        f.write(json.dumps({"ev": "commit", "round_s": r}) + "\n")
            run("clean", [15.0] + [13.2] * 40 + [14.5])
            run("bad", [15.0] + [13.2] * 26 + [14.8] * 16)
            self.assertEqual(B.qc("clean")["qc"], "ok")
            q = B.qc("bad")
            self.assertEqual(q["slow_rounds"], "16/42")
            self.assertTrue(q["qc"].startswith("host-disturbed"))
            self.assertEqual(B.qc("missing"), {})

    def test_async_runs_use_per_client_task_turnaround(self):
        """No round_s in async commits: per-task turnaround / the client's own p25, 1.25x."""
        with tempfile.TemporaryDirectory() as d, mock.patch.object(B, "REPO", d):
            def run(name, per_client):
                os.makedirs(os.path.join(d, "results", name))
                with open(os.path.join(d, "results", name, "events.jsonl"), "w") as f:
                    for cid, ts in per_client.items():
                        for t in ts:
                            f.write(json.dumps({"ev": "update_accepted", "cid": cid, "turnaround_s": t}) + "\n")
                            f.write(json.dumps({"ev": "commit", "staleness": 0}) + "\n")
            # c0 fast, c1 4x slower: normalised per client, so speed differences are not flagged
            run("clean", {0: [6.0] + [3.0] * 20 + [3.6], 1: [20.0] + [12.0] * 6})
            run("bad", {0: [6.0] + [3.0] * 12 + [4.2] * 8, 1: [20.0] + [12.0] * 6})
            q = B.qc("clean")
            self.assertEqual((q["qc"], q["slow_rounds"]), ("ok", "0/27 tasks"))
            q = B.qc("bad")
            self.assertEqual(q["slow_rounds"], "8/26 tasks")
            self.assertTrue(q["qc"].startswith("host-disturbed"))


class TestHostLoad(unittest.TestCase):
    def test_sampler_sees_a_busy_host_process(self):
        import subprocess
        import sys
        from emu import hostload
        if not os.path.exists("/proc/self/stat"):
            self.skipTest("needs /proc")
        p = subprocess.Popen([sys.executable, "-c", "import time\nt=time.time()\nwhile time.time()-t<3: pass"])
        try:
            h = hostload.HostLoad(0.5)
            with mock.patch.object(hostload, "_in_container", lambda pid: False):
                h.start()
                p.wait()
                h.stop()
        finally:
            p.kill()
        sm = h.summary()
        self.assertGreater(sm["other_cpu_cores_max"], 0.7)
        self.assertTrue(any(t["comm"].startswith("python") for t in sm["top"]), sm["top"])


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

    def test_joint_grid_add(self):
        from emu import freeze

        def row(th, ep, area):
            return {"strategy": "add", "acc_time_area": str(area), "final_val_acc": "0.6", "versions": "9",
                    "accepted": "20", "run_id": f"r{th}_{ep}", "accepted_by_client": "c0:18 c1:2",
                    "summary": {"strategy": {"params": {"theta_t_s": 3 * th, "epsilon_s": 3 * ep}}},
                    "cfg": {"strategy": {"theta_rel": th, "eps_rel": ep, "history": 3}}}
        rows = [row(0.4, 0.5, 0.30), row(0.4, 1.0, 0.45), row(1.5, 0.5, 0.4505), row(1.5, 1.0, 0.2)]
        chosen, grid, fixed = freeze.select_param(rows, "add", freeze.DYN_GRIDS)
        self.assertEqual(chosen, (1.5, 0.5))     # best; the default (0.4, 0.5) is not within the tie
        self.assertEqual(fixed, {"history": 3})
        rows[0] = row(0.4, 0.5, 0.4495)
        chosen, grid, _ = freeze.select_param(rows, "add", freeze.DYN_GRIDS)
        self.assertEqual(chosen, (0.4, 0.5))     # within 0.002 of the best: the default wins
        self.assertEqual(grid[0]["clients_covered"], 2)


if __name__ == "__main__":
    unittest.main()
