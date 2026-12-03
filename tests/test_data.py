import gzip
import json
import os
import tempfile
import unittest

import numpy as np
import torch

from fl.data import dirichlet_partition, load_eval_set, make_shards, stratified_holdout
from fl.models import build_model
from fl.train import local_train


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


def fake_raw(d, n=1200, seed=0):
    """Tiny Fashion-MNIST-format files (idx, gzip) for the shard pipeline."""
    rng = np.random.default_rng(seed)
    for split, m in (("train", n), ("t10k", 200)):
        x = rng.integers(0, 256, (m, 28, 28), dtype=np.uint8)
        y = (np.arange(m) % 10).astype(np.uint8)
        with gzip.open(os.path.join(d, f"{split}-images-idx3-ubyte.gz"), "wb") as f:
            f.write(b"\0" * 16 + x.tobytes())
        with gzip.open(os.path.join(d, f"{split}-labels-idx1-ubyte.gz"), "wb") as f:
            f.write(b"\0" * 8 + y.tobytes())


class TestValidationSplit(unittest.TestCase):
    labels = np.repeat(np.arange(10), 600).astype(np.uint8)  # balanced like Fashion-MNIST

    def test_stratified_fixed_and_disjoint(self):
        v1, r1 = stratified_holdout(self.labels, 500, seed=0)
        v2, _ = stratified_holdout(self.labels, 500, seed=0)
        v3, _ = stratified_holdout(self.labels, 500, seed=1)
        np.testing.assert_array_equal(v1, v2)
        self.assertFalse(np.array_equal(v1, v3))
        self.assertEqual(len(v1), 500)
        self.assertEqual(np.bincount(self.labels[v1], minlength=10).tolist(), [50] * 10)
        self.assertEqual(len(np.intersect1d(v1, r1)), 0)
        self.assertEqual(len(v1) + len(r1), len(self.labels))

    def test_uneven_classes_sum_exactly(self):
        labels = np.random.default_rng(0).integers(0, 10, 777)
        v, _ = stratified_holdout(labels, 101, seed=0)
        self.assertEqual(len(v), 101)

    def test_shards_exclude_val_and_data_seed_independent_of_split(self):
        with tempfile.TemporaryDirectory() as d:
            raw = os.path.join(d, "raw"); os.makedirs(raw)
            fake_raw(raw)
            out = make_shards(raw, os.path.join(d, "shards"), 4, 0.5, seed=3, val_size=200, split_seed=0)
            meta = json.load(open(os.path.join(out, "partition.json")))
            self.assertEqual(meta["val"]["n"], 200)
            self.assertEqual(meta["n_train_pool"], 1000)
            self.assertEqual(sum(c["n_samples"] for c in meta["clients"]), 1000)
            vx, vy = load_eval_set("val", raw, os.path.join(d, meta["val"]["path"]))
            self.assertEqual(len(vx), 200)
            self.assertEqual(np.bincount(vy).tolist(), [20] * 10)
            # client images never include validation images
            val_rows = {r.tobytes() for r in vx}
            for k in range(4):
                with np.load(os.path.join(out, f"client_{k}.npz")) as z:
                    self.assertFalse(val_rows & {r.tobytes() for r in z["x"]})
            # Phase 1 layout (no holdout) partitions the whole train set
            out0 = make_shards(raw, os.path.join(d, "shards"), 4, 0.5, seed=3)
            meta0 = json.load(open(os.path.join(out0, "partition.json")))
            self.assertEqual(sum(c["n_samples"] for c in meta0["clients"]), 1200)
            with self.assertRaises(ValueError):
                load_eval_set("val", raw, None)


class TestLocalWork(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(0)
        self.x = rng.integers(0, 256, (50, 28, 28), dtype=np.uint8)
        self.y = rng.integers(0, 10, 50, dtype=np.uint8)
        torch.set_num_threads(1)

    def test_fixed_steps(self):
        s = local_train(build_model("mcmahan_cnn", 0), self.x, self.y,
                        {"lr": 0.05, "batch_size": 16, "local_steps": 7}, seed=1)
        self.assertEqual(s["n_steps"], 7)  # more than one pass over 50 samples

    def test_epochs(self):
        s = local_train(build_model("mcmahan_cnn", 0), self.x, self.y,
                        {"lr": 0.05, "batch_size": 16, "local_epochs": 2}, seed=1)
        self.assertEqual(s["n_steps"], 2 * 4)  # ceil(50/16) = 4 batches per epoch

    def test_needs_a_mode(self):
        with self.assertRaises(ValueError):
            local_train(build_model("mcmahan_cnn", 0), self.x, self.y, {"lr": 0.05, "batch_size": 16}, seed=1)


if __name__ == "__main__":
    unittest.main()
