import unittest

import numpy as np

from fl.data import dirichlet_partition


class TestDirichlet(unittest.TestCase):
    labels = np.random.default_rng(123).integers(0, 10, 6000).astype(np.uint8)

    def test_disjoint_and_complete(self):
        parts = dirichlet_partition(self.labels, 4, 0.5, seed=0)
        allidx = np.concatenate(parts)
        self.assertEqual(len(allidx), len(self.labels))
        self.assertEqual(len(np.unique(allidx)), len(self.labels))

    def test_deterministic(self):
        a = dirichlet_partition(self.labels, 4, 0.1, seed=7)
        b = dirichlet_partition(self.labels, 4, 0.1, seed=7)
        c = dirichlet_partition(self.labels, 4, 0.1, seed=8)
        for x, y in zip(a, b):
            np.testing.assert_array_equal(x, y)
        self.assertFalse(all(len(x) == len(y) and (x == y).all() for x, y in zip(a, c)))

    def test_alpha_controls_skew(self):
        def skew(alpha):
            parts = dirichlet_partition(self.labels, 4, alpha, seed=1)
            # mean total-variation distance of client label dist from global dist
            g = np.bincount(self.labels, minlength=10) / len(self.labels)
            return np.mean([0.5 * np.abs(np.bincount(self.labels[p], minlength=10) / len(p) - g).sum()
                            for p in parts])
        self.assertLess(skew(100), 0.05)
        self.assertGreater(skew(0.1), skew(0.5))
        self.assertGreater(skew(0.5), skew(100))

    def test_min_size(self):
        for p in dirichlet_partition(self.labels, 4, 0.1, seed=3, min_size=50):
            self.assertGreaterEqual(len(p), 50)


if __name__ == "__main__":
    unittest.main()
