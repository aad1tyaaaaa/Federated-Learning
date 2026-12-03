"""Phase 0 CPU benchmark: local SGD steps of a small CNN on Fashion-MNIST.

Runs inside the fl6g-torch image under a given CPU/memory cgroup limit and prints ONE JSON
line with per-step timings, peak RSS, and the container's own cgroup readings.

Model = the "CNN" from McMahan et al. 2017 (FedAvg paper): two 5x5 conv layers (32, 64
channels) with 2x2 max-pool, FC 512, softmax output (~1.66M params).

Usage: python3 bench_cnn.py --data /data/fashion-mnist --threads 1 --seconds 25
"""
import argparse, gzip, json, os, resource, socket, statistics, threading, time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def rss_mb() -> float:
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024
    return float("nan")


def peak_rss_mb() -> float:
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024  # KiB on Linux


def cg(name: str):
    try:
        with open(f"/sys/fs/cgroup/{name}") as f:
            return f.read().strip()
    except OSError:
        return None


class FreqSampler(threading.Thread):
    """Samples scaling_cur_freq (MHz) of the CPUs this process may run on, every 0.5 s.

    CPU frequency scaling changes how fast a CPU quota really is (see PHASE0_REPORT), so
    every benchmark records the clock it actually ran at.
    """

    def __init__(self):
        super().__init__(daemon=True)
        self.cpus = sorted(os.sched_getaffinity(0))
        self.samples, self.stop = [], threading.Event()

    def run(self):
        while not self.stop.wait(0.5):
            for c in self.cpus:
                v = cg_path(f"/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_cur_freq")
                if v:
                    self.samples.append(int(v) / 1000)

    def summary(self):
        s = sorted(self.samples)
        if not s:
            return None
        return {"cpus": self.cpus, "n": len(s), "min": s[0], "median": s[len(s) // 2], "max": s[-1]}


def cg_path(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return None


def load_idx_images(path):
    with gzip.open(path, "rb") as f:
        return np.frombuffer(f.read(), np.uint8, offset=16).reshape(-1, 28, 28)


def load_idx_labels(path):
    with gzip.open(path, "rb") as f:
        return np.frombuffer(f.read(), np.uint8, offset=8)


class McMahanCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.c1 = nn.Conv2d(1, 32, 5, padding=2)
        self.c2 = nn.Conv2d(32, 64, 5, padding=2)
        self.f1 = nn.Linear(64 * 7 * 7, 512)
        self.f2 = nn.Linear(512, 10)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.c1(x)), 2)
        x = F.max_pool2d(F.relu(self.c2(x)), 2)
        return self.f2(F.relu(self.f1(x.flatten(1))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="/data/fashion-mnist")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--seconds", type=float, default=25.0, help="measurement budget")
    ap.add_argument("--max-steps", type=int, default=400)
    ap.add_argument("--warmup", type=int, default=5)
    ap.add_argument("--client-samples", type=int, default=15000, help="for epoch estimate")
    ap.add_argument("--label", default="")
    a = ap.parse_args()

    torch.set_num_threads(a.threads)
    torch.manual_seed(0)
    rss0 = rss_mb()
    x = load_idx_images(os.path.join(a.data, "train-images-idx3-ubyte.gz"))
    y = load_idx_labels(os.path.join(a.data, "train-labels-idx1-ubyte.gz"))
    xt = load_idx_images(os.path.join(a.data, "t10k-images-idx3-ubyte.gz"))[:2000]
    yt = load_idx_labels(os.path.join(a.data, "t10k-labels-idx1-ubyte.gz"))[:2000]
    # One client holds 1/4 of the training set (uint8, converted per batch to save RAM).
    x, y = x[: a.client_samples], y[: a.client_samples]
    rss_data = rss_mb()

    model = McMahanCNN()
    n_params = sum(p.numel() for p in model.parameters())
    opt = torch.optim.SGD(model.parameters(), lr=0.05)
    rng = np.random.default_rng(0)

    def batch():
        idx = rng.integers(0, len(x), a.batch)
        xb = torch.from_numpy(x[idx].astype(np.float32) / 255.0).unsqueeze(1)
        return xb, torch.from_numpy(y[idx].astype(np.int64))

    def step():
        xb, yb = batch()
        opt.zero_grad(set_to_none=True)
        loss = F.cross_entropy(model(xb), yb)
        loss.backward()
        opt.step()
        return loss.item()

    for _ in range(a.warmup):
        step()
    cpu_stat0 = cg("cpu.stat")
    sampler = FreqSampler()
    sampler.start()
    times = []
    t_start = time.perf_counter()
    while len(times) < a.max_steps and time.perf_counter() - t_start < a.seconds:
        t0 = time.perf_counter()
        step()
        times.append(time.perf_counter() - t0)
    wall = time.perf_counter() - t_start
    cpu_stat1 = cg("cpu.stat")
    sampler.stop.set()

    # Server-side style evaluation on 2000 test images.
    model.eval()
    t0 = time.perf_counter()
    with torch.no_grad():
        correct = 0
        for i in range(0, len(xt), 500):
            xb = torch.from_numpy(xt[i : i + 500].astype(np.float32) / 255.0).unsqueeze(1)
            correct += (model(xb).argmax(1).numpy() == yt[i : i + 500]).sum()
    eval_s = time.perf_counter() - t0

    # Serialized model size (float32 state_dict as raw bytes) -> network cost per update.
    model_bytes = sum(t.numel() * t.element_size() for t in model.state_dict().values())

    def parse_stat(s):
        return dict(l.split() for l in s.splitlines()) if s else {}

    s0, s1 = parse_stat(cpu_stat0), parse_stat(cpu_stat1)
    steps_per_epoch = -(-a.client_samples // a.batch)
    mean = statistics.fmean(times)
    out = {
        "label": a.label,
        "host": os.environ.get("FL6G_HOST", socket.gethostname()),
        "torch": torch.__version__,
        "cpu_mhz_during": sampler.summary(),
        "threads": a.threads,
        "batch": a.batch,
        "n_params": n_params,
        "model_bytes_fp32": model_bytes,
        "steps_measured": len(times),
        "wall_s": round(wall, 3),
        "step_ms_mean": round(mean * 1e3, 2),
        "step_ms_median": round(statistics.median(times) * 1e3, 2),
        "step_ms_p90": round(sorted(times)[int(0.9 * (len(times) - 1))] * 1e3, 2),
        "step_ms_max": round(max(times) * 1e3, 2),
        "samples_per_s": round(a.batch / mean, 1),
        "epoch_s_est": round(steps_per_epoch * mean, 1),
        "eval_2000_s": round(eval_s, 3),
        "rss_mb_after_import": round(rss0, 1),
        "rss_mb_after_data": round(rss_data, 1),
        "peak_rss_mb": round(peak_rss_mb(), 1),
        "cgroup": {
            "cpu.max": cg("cpu.max"),
            "cpuset.cpus.effective": cg("cpuset.cpus.effective"),
            "memory.max": cg("memory.max"),
            "memory.peak_mb": round(int(cg("memory.peak") or 0) / 2**20, 1),
            "nr_throttled_during": int(s1.get("nr_throttled", 0)) - int(s0.get("nr_throttled", 0)),
            "throttled_ms_during": round((int(s1.get("throttled_usec", 0)) - int(s0.get("throttled_usec", 0))) / 1e3, 1),
        },
    }
    print(json.dumps(out), flush=True)


if __name__ == "__main__":
    main()
