import unittest

from emu import calibrate


class TestCalibrate(unittest.TestCase):
    pts = [(1.0, 100.0), (0.5, 210.0), (0.25, 430.0), (0.125, 900.0)]

    def test_exact_quota_args(self):
        self.assertEqual(calibrate.cpu_args(0.9128), ["--cpu-period", "100000", "--cpu-quota", "91000"])
        self.assertEqual(calibrate.grid(0.996), 1.0)
        self.assertEqual(calibrate.grid(0.1335), 0.13)
        self.assertEqual(calibrate.quota_us(0.001), 1000)  # at least one grid step

    def test_solve_interpolates_log_log(self):
        q, w = calibrate.solve_quota(self.pts, 210.0)
        self.assertAlmostEqual(q, 0.5)
        self.assertIsNone(w)
        q, _ = calibrate.solve_quota(self.pts, 300.0)
        self.assertTrue(0.25 < q < 0.5)
        q, w = calibrate.solve_quota(self.pts, 90.0)        # faster than a full core: clamp
        self.assertEqual((q, w is not None), (1.0, True))
        q, w = calibrate.solve_quota(self.pts, 1800.0)      # beyond the sweep: extrapolate
        self.assertLess(q, 0.125)
        self.assertIn("extrapolated", w)

    def test_slope_and_fingerprint(self):
        self.assertAlmostEqual(calibrate.local_slope(self.pts, 0.4), -1.034, places=2)
        ident = {"hostname": "h", "power_profile": "performance"}
        self.assertEqual(calibrate.fingerprint(ident), calibrate.fingerprint(dict(ident)))
        self.assertNotEqual(calibrate.fingerprint(ident), calibrate.fingerprint({**ident, "power_profile": "power-saver"}))

    def test_duty_cycle_identity(self):
        import json
        import os
        p = os.path.join(calibrate.CAL_DIR, "1394ca20b6ab.json")
        if os.path.exists(p):  # the default mode keeps existing fingerprints
            with open(p) as f:
                ident = json.load(f)["identity"]
            self.assertEqual(calibrate.fingerprint(ident), "1394ca20b6ab")
        prof = {"hostname": "h", "cpu": {"model": "m", "logical": 8}, "memory_mib": {"MemTotal": 8192},
                "cpufreq": {}}
        a = calibrate.identity(prof, "img", ["0"], "cnn", 32, 1)
        b = calibrate.identity(prof, "img", ["0"], "cnn", 32, 1, [25, 20.0])
        self.assertNotIn("duty", a)
        self.assertEqual(b["duty"], {"busy_steps": 25, "round_s": 20.0})
        self.assertNotEqual(calibrate.fingerprint(a), calibrate.fingerprint(b))

    def test_bench_duty_cycle(self):
        import json
        import subprocess
        import sys
        try:
            import torch  # noqa: F401
        except ImportError:
            self.skipTest("needs torch (run in the container)")
        out = subprocess.run([sys.executable, "-m", "fl.bench", "--busy-steps", "3", "--round-s", "0.8",
                              "--max-s", "2.0"], capture_output=True, text=True, timeout=60).stdout
        steps = [json.loads(l) for l in out.splitlines() if '"dt"' in l]
        ends = [s["t_end"] for s in steps]
        gaps = [b - a for a, b in zip(ends, ends[1:])]
        big = [i for i, g in enumerate(gaps) if g > 0.3]
        self.assertTrue(big)                                 # idle after each cycle
        self.assertTrue(all((i + 1) % 3 == 0 for i in big))  # only after every 3rd step


if __name__ == "__main__":
    unittest.main()
