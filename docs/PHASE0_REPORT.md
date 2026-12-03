# Phase 0: environment check (dev laptop baseline)

> **Scope:** these measurements come from the **dev laptop**, not the machine that will
> run the final experiments. They show that the emulation approach works (Docker,
> netem/tbf, cgroups), and they serve as a reference for sizing. **None of these numbers
> go into the final report.** On the target machine, follow
> [TARGET_HOST.md](TARGET_HOST.md) and run `bash scripts/phase0_all.sh`, which writes
> `results/phase0_<hostname>.json` with pass/fail checks.

Date: 2026-12-03. Detailed 25 s benchmark: `results/phase0_devlaptop_v1.json` (taken at
commit `bb0afc4`, scripts uncommitted). Re-check with the portable pipeline (10 s
benchmark, quotas 1.0/0.75/0.5/0.25): `results/phase0_ved-Predator-PH315-51.json`. All 11
required checks passed.

## Summary

| Check | Result |
|---|---|
| Docker Engine (rootful, official repo, noble) | **OK**: 29.10.1, containerd v2.4.2, cgroup v2 + systemd driver, data-root `/var/lib/docker` |
| netem delay + loss in container | **OK**: RTT 0.10 → 100.16 ms; loss 3.0 % over 500 pings (2 % set) |
| tbf rate limit in container | **OK**: 10 mbit → iperf3 9.47 Mbit/s received |
| netem + tbf chained | **OK**: 50 ms → RTT 50.15 ms; 5 mbit → 4.67 Mbit/s |
| ifb inside container | **OK** |
| cgroup limits read back | **OK**: `cpu.max = 50000 100000`, `memory.max = 536870912`, `cpuset.cpus.effective = 0-1` |
| CPU benchmark | Ran. **Issue:** CPU frequency scaling makes quota → speed nonlinear (see §5) |
| RAM for 4 clients + server | Fits: ~1.5 GB steady, ~2.75 GB worst-case peak, against ~3.5 GB available |

## 1. Host inventory

| Item | Value |
|---|---|
| OS | Linux Mint 22.3 (Zena), Ubuntu 24.04 `noble` base |
| Kernel | 7.0.0-44-generic |
| CPU | i5-8300H, 4 cores / 8 threads. Logical CPU *n* and *n+4* share physical core *n* |
| CPU frequency | `intel_pstate`, governor `powersave`, EPP `power`, power profile **power-saver**, turbo **off**, 800–2300 MHz, on AC power |
| RAM | 7777 MiB total, ~3.5 GiB available at start (1.1–1.5 GiB "free") |
| Swap | 2047 MiB, 0 used |
| Disk | `/` ext4 117 G (60 G free); `/media/ved/Data` NTFS/fuseblk 401 G (384 G free) |
| cgroup | v2; controllers `cpuset cpu io memory hugetlb pids rdma misc dmem` |
| tc | iproute2 6.1.0 on host. `sch_netem`, `sch_tbf`, `ifb` are modules (=m), not loaded at start, and **autoloaded** when containers ran `tc` (in-memory only, not persistent) |
| Tools | Python 3.12.3, git 2.43.0; host iperf3 not installed (not needed, it runs in containers) |

## 2. Docker

Docker Engine was already installed from `https://download.docker.com/linux/ubuntu`
(suite `noble`, key `/etc/apt/keyrings/docker.asc`): docker-ce 29.10.1, containerd.io
2.4.2, buildx 0.39.1, compose 5.8.1, rootless-extras. The system units were **masked**, and
the CLI pointed at a `rootless` context with no daemon running. The user ran:

```bash
sudo systemctl unmask docker.service docker.socket containerd.service
sudo systemctl enable --now containerd.service docker.socket docker.service
sudo usermod -aG docker ved
```

Then `docker context use default` (a user-level CLI setting). Until the next login,
commands are run through `sg docker -c "..."`. The rootless user service was left
disabled and untouched.

Images (from `docker/`):
- `fl6g-nettools:p0`: Alpine 3.20.10 + iproute2 6.9.0 (tc), iputils 20240117, iperf3 3.17.1 (16.6 MB)
- `fl6g-torch:p0`: python:3.12-slim, Python 3.12.16, **torch 2.15.0+cpu**, numpy 2.5.5 (1.5 GB).
  The Dockerfile is now pinned to these versions.

## 3. netem / tbf (`bash scripts/phase0_net.sh`)

Two containers on a user bridge network `p0-net` with `--cap-add NET_ADMIN`. Qdisc on
container A `eth0` egress. B runs `iperf3 -s`. Everything was removed afterwards.

| Test | Command (in A) | Measured |
|---|---|---|
| Baseline | (none) | ping 100 pkts: 0 % loss, RTT avg 0.100 ms; iperf3 22.6 Gbit/s |
| Delay + loss | `tc qdisc replace dev eth0 root handle 1: netem delay 100ms loss 2%` | 500 pkts: 485 received (3.0 % loss), RTT 100.09 / 100.16 / 100.42 ms |
| Rate | `tc qdisc replace dev eth0 root tbf rate 10mbit burst 32kbit latency 400ms` | iperf3 10 s: 10.2 sender / **9.47 receiver** Mbit/s |
| Chained | `netem delay 50ms` (root 1:) + `tbf rate 5mbit` (parent 1:1) | RTT 50.15 ms; iperf3 **4.67** Mbit/s received |
| ifb | `ip link add ifb0 type ifb` | ok (ingress shaping possible inside the namespace) |

The 3.0 % loss against 2 % configured is within sampling noise for n=500 (σ ≈ 0.63 %).
Delay applies one-way on A's egress, so the full RTT increase shows up when only one side is shaped.

## 4. cgroups

`docker run --cpus 0.5 --memory 512m --cpuset-cpus 0,1`. Read back inside the container:
`cpu.max = 50000 100000`, `memory.max = 536870912`, `memory.swap.max = 536870912`,
`cpuset.cpus.effective = 0-1`.

**Note:** without `--memory-swap`, Docker lets a container use as much swap as RAM. Always
pass `--memory-swap` equal to `--memory` so memory pressure behaves the same in every run.

## 5. CPU benchmark (`bash scripts/phase0_bench.sh`, `scripts/bench_cnn.py`)

Model: the CNN from McMahan et al. 2017 (conv5×5 32 → pool → conv5×5 64 → pool →
FC 512 → FC 10). **1,663,370 params = 6.65 MB fp32 per model transfer.** SGD, batch 32,
1/4 of Fashion-MNIST (15,000 samples) per client, 25 s measurement after 5 warm-up steps.
Data loaded from `data/fashion-mnist` (official Zalando files, MD5-verified by `scripts/get_fmnist.sh`).

### 5a. One container at a time, pinned to CPU 2, `torch.set_num_threads(1)`

| `--cpus` | step mean / median / p90 (ms) | samples/s | est. local epoch (15k) | slowdown vs 1.0 | throttled |
|---|---|---|---|---|---|
| none | 74.2 / 73.2 / 81.3 | 431 | 35 s | – | 0 |
| 1.0 | 66.2 / 65.6 / 68.8 | 484 | 31 s | 1.0× | 1 period |
| 0.5 | 352.5 / 371.3 / 385.7 | 91 | 165 s | **5.3×** (expected 2×) | 250 periods, 12.5 s |
| 0.25 | 772.3 / 795.7 / 802.2 | 41 | 362 s | **11.7×** (expected 4×) | 255 periods, 19.1 s |
| 1.0, unpinned, 8 threads | 575.1 / 592.2 / 609.7 | 56 | 270 s | 8.7× | 253 periods, 176 s |

### 5b. Four clients at once, one physical core each (CPUs 0–3), 1 thread, `--memory 768m`

| client | `--cpus` | step mean / median (ms) | samples/s | est. epoch | relative speed |
|---|---|---|---|---|---|
| c0 | 1.0 | 82.0 / 81.5 | 390 | 39 s | 1.00 |
| c1 | 0.5 | 174.0 / 179.3 | 184 | 82 s | 0.47 |
| c2 | 0.5 | 176.7 / 181.4 | 181 | 83 s | 0.46 |
| c3 | 0.25 | 503.5 / 600.1 | 64 | 236 s | 0.16 |

Evaluation of 2000 test images took 2.0 s at `--cpus 1.0` and 10–21 s at 0.25–0.5.

### 5c. Why the quota → speed mapping is nonlinear

The machine is in the **power-saver** profile (EPP `power`, turbo off). I sampled
`scaling_cur_freq` of CPU 2 during a run: **2300 MHz at `--cpus 1.0` and 800–900 MHz at
`--cpus 0.5`.** A core that's idle half the time because of CFS throttling gets clocked
down, so a 0.5 quota buys about a fifth of the throughput, not half. With 4 clients
running, the CPU package stayed busier and clocks were higher, so the same quota ran
about 2× faster (174 ms vs 352 ms). As a result, effective client speed depends on
**what else is running**, which breaks comparability between arms. Also, `--cpus` without
a cpuset plus torch's default 8 threads causes heavy throttling (575 ms/step). Always pin
cpusets and set the thread count to the quota.

## 6. Memory

- Per client process: RSS 222 MB after `import torch`, 276 MB after loading data,
  **peak 490–545 MB** (gzip decompression + first backward pass); cgroup `memory.peak`
  396–472 MB. Steady state from `docker stats` mid-run: 83–303 MB.
- Server (estimated, same image): ~550 MB peak (torch + test set + a few 6.65 MB model
  copies for FedBuff/SAFA buffers).
- 4 clients concurrently: host "available" dropped 3504 → 2805 MiB (−699 MiB) mid-run.
- **Estimate:** 4 clients + server ≈ 1.5 GB steady, ≈ 2.75 GB if all peak together.
  That fits in the ~3.5 GB available now, with ~0.7 GB headroom in the worst case.
  Use `--memory 768m --memory-swap 768m` per client. Pre-sharding data into per-client
  `.npy` files in Phase 1 lowers the load-time peak.

## 7. Recommendations (apply to any host, the target machine included)

What carries over from the dev laptop is **how** the measurements behave, not their values:

1. **Control CPU frequency on whatever machine runs the experiments.** On this laptop, a
   throttled core dropped from 2300 MHz to 800–900 MHz under power-saver, so a 0.5 quota
   bought about a fifth of the throughput when running alone. The target machine probably
   has its own power management. Fix it per batch ([TARGET_HOST.md §3](TARGET_HOST.md))
   and record it. `bench_cnn.py` now samples the clock during every run, and
   `phase0_collect.py` warns when it varies by more than 10 %.
2. **Specify heterogeneity as relative speeds and calibrate quotas on the host.** A quota
   is not a speed. Even within one run, nominal 1.0/0.75/0.5/0.25 measured
   1 : 0.71 : 0.43 : 0.13 here. Calibrate with all clients running at once (Phase 1,
   [ARCHITECTURE.md §3.1](ARCHITECTURE.md)).
3. **Placement comes from the topology** (`scripts/host_profile.py --placement`): one
   physical core per client and one PyTorch thread per client. The server goes on spare
   cores if there are any, otherwise on SMT siblings. Never run unpinned with torch's
   default thread count (575 ms vs 66 ms/step here). A target machine with 6+ physical
   cores avoids this laptop's "server shares client cores" warning.
4. **Network budget:** the model is 6.65 MB fp32 on every host, so a transfer takes ~5.3 s
   at 10 Mbit/s and ~53 s at 1 Mbit/s. Link schedules (and the top-k/quantization arm)
   are designed around transfer time. Netem/tbf behaved exactly as configured here, and
   `phase0_all.sh` re-checks them on the target machine.
5. **Memory:** about 0.55 GB peak per client process (torch import + data load). For
   4 clients + server, plan for ~2.75 GB peak. The target machine should have ≥ 3.5 GB
   available. Always pass `--memory-swap` equal to `--memory`.
6. **Provisional quotas, dev laptop only:** `--cpus 1.0 / 0.75 / 0.5 / 0.25` on CPUs 0–3,
   server on 4–7, for developing Phase 1. Final quotas come from calibration on the
   target machine.

## 8. What failed / caveats

- The quota → speed nonlinearity (§5c) was caused by host power management, not Docker.
  It may look different on the target machine, which is why quotas are calibrated per host.
- Re-check run (10 s, portable pipeline): the laptop had ~3.0 GB available at the time,
  so the memory check warned (252 MB headroom against an estimated 2.74 GB peak).
- The `lsmod`-based module check in `phase0_net.sh` reported "not loaded" while
  `/proc/modules` showed them loaded. The check now reads `/proc/modules`.
- Phase 0 benchmarks ran with the desktop session active (browser, IDE). Background load was not controlled.
