"""Fashion-MNIST loading and Dirichlet label partitioning.

Partitioning follows Hsu, Qi and Brown 2019 ("Measuring the effects of non-identical data
distribution..."): for every class c, draw p_c ~ Dir(alpha * 1_K) and split that class's
samples across the K clients by p_c. alpha=100 is close to IID; 0.5 and 0.1 are
increasingly skewed. Re-draws (from the same seeded RNG, so still deterministic) until
every client has at least `min_size` samples.

Validation split (Phase 2): before partitioning, a fixed stratified validation set
(default 5,000 images) is held out of the 60,000 training images with `split_seed`, which
is independent of the run seed. Only the remaining 55,000 are partitioned across clients.
The server evaluates on "val" (tuning) or "test" (reported runs). `val_size = 0` gives the
Phase 1 behaviour (whole train set partitioned, no validation set).

Seeds: `data_seed` (default = run seed) drives the Dirichlet partition, so the partition
can stay fixed while training seeds vary.

CLI (run inside the fl6g image):
  python -m fl.data make-shards --raw /data/fashion-mnist --out /data/shards \
      --clients 4 --alpha 0.5 --data-seed 0 --val-size 5000 --split-seed 0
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


def stratified_holdout(labels: np.ndarray, n_val: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """(val_idx, rest_idx), both sorted. Per-class quotas proportional to class frequency
    (largest remainder), samples within a class drawn with `seed`."""
    rng = np.random.default_rng(seed)
    classes, counts = np.unique(labels, return_counts=True)
    exact = n_val * counts / counts.sum()
    quota = np.floor(exact).astype(int)
    for i in np.argsort(-(exact - quota), kind="stable")[: n_val - quota.sum()]:
        quota[i] += 1
    val = []
    for c, q in zip(classes, quota):
        idx = np.flatnonzero(labels == c)
        val.append(rng.permutation(idx)[:q])
    val_idx = np.sort(np.concatenate(val))
    rest = np.setdiff1d(np.arange(len(labels)), val_idx)
    return val_idx, rest


def split_path(root: str, n_val: int, split_seed: int) -> str:
    return os.path.join(root, f"fmnist_val{n_val}_s{split_seed}.npz")


def make_val_split(raw_dir: str, root: str, n_val: int, split_seed: int) -> tuple[str, np.ndarray]:
    """Writes the validation images to <root>/fmnist_val<n>_s<seed>.npz; returns (path, rest_idx)."""
    x, y = load_split(raw_dir, "train")
    val_idx, rest = stratified_holdout(y, n_val, split_seed)
    path = split_path(root, n_val, split_seed)
    if not os.path.exists(path):
        os.makedirs(root, exist_ok=True)
        np.savez(path, x=x[val_idx], y=y[val_idx], idx=val_idx)
    return path, rest


def load_eval_set(name: str, raw_dir: str, val_path: str | None = None) -> tuple[np.ndarray, np.ndarray]:
    if name == "test":
        return load_split(raw_dir, "test")
    if name == "val":
        if not val_path:
            raise ValueError("eval_set 'val' needs a validation split (data.val_size > 0)")
        with np.load(val_path) as d:
            return d["x"], d["y"]
    raise ValueError(f"eval_set must be 'val' or 'test', not {name!r}")


def shard_dir(root: str, n_clients: int, alpha: float, seed: int, val_size: int = 0, split_seed: int = 0) -> str:
    if not val_size:
        return os.path.join(root, f"fmnist_K{n_clients}_a{alpha:g}_s{seed}")  # Phase 1 layout
    return os.path.join(root, f"fmnist_K{n_clients}_a{alpha:g}_d{seed}_val{val_size}s{split_seed}")


def make_shards(raw_dir: str, out_root: str, n_clients: int, alpha: float, seed: int,
                val_size: int = 0, split_seed: int = 0) -> str:
    """`seed` is the data seed (partition). Train indices in partition.json refer to the
    original 60,000-image train set."""
    out = shard_dir(out_root, n_clients, alpha, seed, val_size, split_seed)
    meta_path = os.path.join(out, "partition.json")
    if os.path.exists(meta_path):
        return out
    x, y = load_split(raw_dir, "train")
    pool = np.arange(len(y))
    val = None
    if val_size:
        vpath, pool = make_val_split(raw_dir, os.path.join(out_root, "..", "splits"), val_size, split_seed)
        with np.load(vpath) as d:
            vy, vidx = d["y"], d["idx"]
        val = {"path": os.path.relpath(os.path.abspath(vpath), os.path.abspath(os.path.join(out_root, ".."))),
               "n": int(val_size), "split_seed": int(split_seed),
               "label_counts": np.bincount(vy, minlength=10).tolist(),
               "indices_sha256": hashlib.sha256(vidx.astype(np.int64).tobytes()).hexdigest()[:16]}
    parts = [pool[p] for p in dirichlet_partition(y[pool], n_clients, alpha, seed)]
    os.makedirs(out, exist_ok=True)
    meta = {"dataset": "fashion-mnist", "n_clients": n_clients, "alpha": alpha, "seed": seed,
            "data_seed": seed, "val": val, "n_train_pool": int(len(pool)),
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
    m.add_argument("--data-seed", "--seed", dest="seed", type=int, required=True)
    m.add_argument("--val-size", type=int, default=0)
    m.add_argument("--split-seed", type=int, default=0)
    a = ap.parse_args()
    out = make_shards(a.raw, a.out, a.clients, a.alpha, a.seed, a.val_size, a.split_seed)
    print(out)
    print(open(os.path.join(out, "partition.json")).read())


if __name__ == "__main__":
    main()
