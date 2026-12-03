"""Fashion-MNIST loading and Dirichlet label partitioning.

Partitioning follows Hsu, Qi and Brown 2019 ("Measuring the effects of non-identical data
distribution..."): for every class c, draw p_c ~ Dir(alpha * 1_K) and split that class's
samples across the K clients by p_c. alpha=100 is close to IID; 0.5 and 0.1 are
increasingly skewed. Re-draws (from the same seeded RNG, so still deterministic) until
every client has at least `min_size` samples.

CLI (run inside the fl6g image):
  python -m fl.data make-shards --raw /data/fashion-mnist --out /data/shards \
      --clients 4 --alpha 0.5 --seed 0
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os

import numpy as np

FILES = {
    "train_x": "train-images-idx3-ubyte.gz",
    "train_y": "train-labels-idx1-ubyte.gz",
    "test_x": "t10k-images-idx3-ubyte.gz",
    "test_y": "t10k-labels-idx1-ubyte.gz",
}


def _idx(path: str, offset: int) -> np.ndarray:
    with gzip.open(path, "rb") as f:
        return np.frombuffer(f.read(), np.uint8, offset=offset).copy()


def load_split(raw_dir: str, split: str) -> tuple[np.ndarray, np.ndarray]:
    """Returns (x uint8 [N,28,28], y uint8 [N]) for split 'train' or 'test'."""
    x = _idx(os.path.join(raw_dir, FILES[f"{split}_x"]), 16).reshape(-1, 28, 28)
    y = _idx(os.path.join(raw_dir, FILES[f"{split}_y"]), 8)
    return x, y


def dirichlet_partition(labels: np.ndarray, n_clients: int, alpha: float, seed: int,
                        min_size: int = 10, max_tries: int = 1000) -> list[np.ndarray]:
    rng = np.random.default_rng(seed)
    classes = np.unique(labels)
    for _ in range(max_tries):
        parts: list[list[int]] = [[] for _ in range(n_clients)]
        for c in classes:
            idx = np.flatnonzero(labels == c)
            rng.shuffle(idx)
            p = rng.dirichlet(np.full(n_clients, alpha))
            cuts = (np.cumsum(p)[:-1] * len(idx)).astype(int)
            for k, chunk in enumerate(np.split(idx, cuts)):
                parts[k].extend(chunk.tolist())
        if min(len(p) for p in parts) >= min_size:
            return [np.sort(np.asarray(p, dtype=np.int64)) for p in parts]
    raise RuntimeError(f"could not reach min_size={min_size} in {max_tries} draws")


def shard_dir(root: str, n_clients: int, alpha: float, seed: int) -> str:
    return os.path.join(root, f"fmnist_K{n_clients}_a{alpha:g}_s{seed}")


def make_shards(raw_dir: str, out_root: str, n_clients: int, alpha: float, seed: int) -> str:
    out = shard_dir(out_root, n_clients, alpha, seed)
    meta_path = os.path.join(out, "partition.json")
    if os.path.exists(meta_path):
        return out
    x, y = load_split(raw_dir, "train")
    parts = dirichlet_partition(y, n_clients, alpha, seed)
    os.makedirs(out, exist_ok=True)
    meta = {"dataset": "fashion-mnist", "n_clients": n_clients, "alpha": alpha, "seed": seed,
            "method": "Dirichlet per class (Hsu et al. 2019)", "clients": []}
    for k, idx in enumerate(parts):
        np.savez(os.path.join(out, f"client_{k}.npz"), x=x[idx], y=y[idx])
        meta["clients"].append({
            "client": k, "n_samples": int(len(idx)),
            "label_counts": np.bincount(y[idx], minlength=10).tolist(),
            "indices_sha256": hashlib.sha256(idx.tobytes()).hexdigest()[:16],
        })
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=1)
    return out


def load_shard(path: str) -> tuple[np.ndarray, np.ndarray]:
    with np.load(path) as d:
        return d["x"], d["y"]


def to_tensor_batch(x: np.ndarray):
    """uint8 [B,28,28] -> float32 tensor [B,1,28,28] in [0,1]."""
    import torch
    return torch.from_numpy(x.astype(np.float32) / 255.0).unsqueeze(1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make-shards")
    m.add_argument("--raw", default="/data/fashion-mnist")
    m.add_argument("--out", default="/data/shards")
    m.add_argument("--clients", type=int, default=4)
    m.add_argument("--alpha", type=float, required=True)
    m.add_argument("--seed", type=int, required=True)
    a = ap.parse_args()
    out = make_shards(a.raw, a.out, a.clients, a.alpha, a.seed)
    print(out)
    print(open(os.path.join(out, "partition.json")).read())


if __name__ == "__main__":
    main()
