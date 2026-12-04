# Run 20261204-055420_p4_dev_fedavg_severe_stable-severe-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 13; wall clock: 601.0 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 79.3 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.185 | 94.74/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.213 | 46.82/46.82 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.236 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.219 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.5612 over a 600.0 s budget; final accuracy 0.7312
- time to target 0.7: 414.8 s
- accepted updates per client: {'0': 14, '1': 14, '2': 13, '3': 13}
- traffic: down 372.7 MB (method extras 0.0), up 359.4 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=14), c1 mean 0.0 / p95 0 / max 0 (n=14), c2 mean 0.0 / p95 0 / max 0 (n=13), c3 mean 0.0 / p95 0 / max 0 (n=13)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 99.14 ms = 1.0x (1.0x), c1 182.26 ms = 1.838x (2.0x), c2 586.64 ms = 5.918x (4.0x), c3 1212.28 ms = 12.228x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 78.9 | 0.3270 | 1.9621 |
| 2 | 120.8 | 0.4444 | 1.5173 |
| 3 | 162.9 | 0.4728 | 1.2664 |
| 4 | 205.0 | 0.6258 | 1.0626 |
| 5 | 247.1 | 0.6538 | 0.9950 |
| 6 | 288.9 | 0.6386 | 0.9414 |
| 7 | 330.5 | 0.6746 | 0.8707 |
| 8 | 372.4 | 0.6842 | 0.8292 |
| 9 | 414.8 | 0.7152 | 0.7725 |
| 10 | 456.3 | 0.7046 | 0.7867 |
| 11 | 498.1 | 0.7260 | 0.7209 |
| 12 | 540.2 | 0.7418 | 0.7064 |
| 13 | 582.2 | 0.7312 | 0.7113 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 14 | 0.59 | 0.00 | 2.48 | 0.59 | 3.68 | 38.46 |
| c1 | 14 | 1.19 | 0.01 | 4.56 | 1.18 | 6.94 | 34.89 |
| c2 | 13 | 2.91 | 0.00 | 14.67 | 2.96 | 20.48 | 21.63 |
| c3 | 13 | 5.80 | 0.00 | 30.31 | 5.77 | 41.93 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 99 | 72.85 |
| c1 | 2.0 | 1.84 | 182 | 140.84 |
| c2 | 4.0 | 5.92 | 587 | 293.94 |
| c3 | 8.0 | 12.23 | 1212 | 579.97 |

Round time: {'median': 41.932, 'min': 41.438, 'max': 78.856}; aggregation: {'median': 0.065, 'total': 0.816}
Predicted healthy round (emu/runlength.py): 26.449 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 56, 'accepted': 54, 'commits': 13, 'leaves': 3}
- traffic: sent 372.7 MB, received 359.4 MB
- peak memory (MB): clients {'c0': 313.9, 'c1': 323.2, 'c2': 316.3, 'c3': 318.8}, server 511.3
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.486 cores, max 0.948; top claude-desktop 0.25, cinnamon 0.097, Xorg 0.081, mintreport-tray 0.017, claude 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
