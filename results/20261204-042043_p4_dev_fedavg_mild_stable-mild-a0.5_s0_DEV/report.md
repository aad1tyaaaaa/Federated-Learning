# Run 20261204-042043_p4_dev_fedavg_mild_stable-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 21; wall clock: 602.6 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 60.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.21 | 94.35/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.232 | 46.51/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.225 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.238 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.6321 over a 600.0 s budget; final accuracy 0.7820
- time to target 0.7: 267.4 s
- accepted updates per client: {'0': 21, '1': 21, '2': 21, '3': 21}
- traffic: down 585.6 MB (method extras 0.0), up 559.0 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=21), c1 mean 0.0 / p95 0 / max 0 (n=21), c2 mean 0.0 / p95 0 / max 0 (n=21), c3 mean 0.0 / p95 0 / max 0 (n=21)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 90.42 ms = 1.054x (1.0x), c1 81.08 ms = 0.946x (1.0x), c2 285.11 ms = 3.325x (2.0x), c3 634.06 ms = 7.394x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 47.6 | 0.3270 | 1.9621 |
| 2 | 75.1 | 0.4444 | 1.5173 |
| 3 | 102.6 | 0.4728 | 1.2664 |
| 4 | 130.0 | 0.6258 | 1.0626 |
| 5 | 157.6 | 0.6538 | 0.9950 |
| 6 | 185.2 | 0.6386 | 0.9414 |
| 7 | 212.5 | 0.6746 | 0.8707 |
| 8 | 240.0 | 0.6842 | 0.8292 |
| 9 | 267.4 | 0.7152 | 0.7725 |
| 10 | 295.3 | 0.7046 | 0.7867 |
| 11 | 322.8 | 0.7260 | 0.7209 |
| 12 | 350.3 | 0.7418 | 0.7064 |
| 13 | 377.7 | 0.7312 | 0.7113 |
| 14 | 405.0 | 0.7464 | 0.6946 |
| 15 | 432.8 | 0.7470 | 0.6843 |
| 16 | 460.4 | 0.7498 | 0.6790 |
| 17 | 488.0 | 0.7494 | 0.6701 |
| 18 | 515.5 | 0.7664 | 0.6346 |
| 19 | 543.3 | 0.7636 | 0.6333 |
| 20 | 570.9 | 0.7738 | 0.6192 |
| 21 | 598.6 | 0.7820 | 0.5976 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 21 | 0.60 | 0.00 | 2.26 | 0.59 | 3.45 | 24.06 |
| c1 | 21 | 1.19 | 0.00 | 2.03 | 1.18 | 4.39 | 23.22 |
| c2 | 21 | 2.91 | 0.01 | 7.13 | 2.90 | 12.95 | 14.65 |
| c3 | 21 | 5.80 | 0.01 | 15.85 | 5.80 | 27.45 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 90 | 78.85 |
| c1 | 1.0 | 0.90 | 81 | 79.09 |
| c2 | 2.0 | 3.15 | 285 | 158.56 |
| c3 | 4.0 | 7.01 | 634 | 327.11 |

Round time: {'median': 27.46, 'min': 27.199, 'max': 47.566}; aggregation: {'median': 0.0553, 'total': 1.167}
Predicted healthy round (emu/runlength.py): 20.128 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 88, 'accepted': 84, 'commits': 21, 'leaves': 3}
- traffic: sent 585.6 MB, received 559.0 MB
- peak memory (MB): clients {'c0': 319.6, 'c1': 322.5, 'c2': 322.5}, server 516.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.49 cores, max 1.158; top claude-desktop 0.255, cinnamon 0.096, Xorg 0.08, mintreport-tray 0.017, claude 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
