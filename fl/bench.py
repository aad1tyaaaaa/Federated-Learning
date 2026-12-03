"""Streaming training benchmark for CPU calibration (runs inside a client-like container).

  python -m fl.bench --model mcmahan_cnn --batch 32 --threads 1

Runs the same SGD step as fl.train.local_train (uint8 -> float batch, forward, cross-entropy,
backward, step) forever on synthetic data, printing one JSON line per step:
    {"i": step, "t_end": unix time at step end, "dt": step seconds}
The host changes the container's CPU quota with `docker update --cpus` while this runs and
slices the stream by time window, so torch is imported once per container, not per quota.
Duty-cycle mode (--busy-steps K --round-s R): after every K steps, sleep until R seconds
since the cycle started (see emu/calibrate.py).
"""
from __future__ import annotations

import argparse
import json
import sys
import time

import numpy as np
import torch
import torch.nn.functional as F

from .data import to_tensor_batch
from .models import build_model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="mcmahan_cnn")
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--max-s", type=float, default=7200)
    ap.add_argument("--busy-steps", type=int, default=0, help="duty cycle: steps per cycle (0 = continuous)")
    ap.add_argument("--round-s", type=float, default=0.0, help="duty cycle: cycle length in seconds")
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    rng = np.random.default_rng(0)
    x = rng.integers(0, 256, (4096, 28, 28), dtype=np.uint8)
    y = rng.integers(0, 10, 4096).astype(np.int64)
    model = build_model(a.model, 0)
    model.train()
    opt = torch.optim.SGD(model.parameters(), lr=0.01)
    t_stop = time.time() + a.max_s
    i = 0
    cycle_start = time.time()
    print(json.dumps({"ready": True, "threads": torch.get_num_threads()}), flush=True)
    while time.time() < t_stop:
        t0 = time.perf_counter()
        idx = rng.integers(0, len(x), a.batch)
        xb, yb = to_tensor_batch(x[idx]), torch.from_numpy(y[idx])
        opt.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model(xb), yb)
        loss.backward()
        opt.step()
        float(loss.item())
        dt = time.perf_counter() - t0
        sys.stdout.write(json.dumps({"i": i, "t_end": round(time.time(), 4), "dt": round(dt, 5)}) + "\n")
        sys.stdout.flush()
        i += 1
        if a.busy_steps and i % a.busy_steps == 0:
            time.sleep(max(0.0, cycle_start + a.round_s - time.time()))  # idle for the rest of the round
            cycle_start = time.time()


if __name__ == "__main__":
    main()
