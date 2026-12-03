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


if __name__ == "__main__":
    unittest.main()
