# Run 20261204-032641_p4_tuning_fedavg_ref_stable-severe-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 13; wall clock: 601.0 s
- git: baa6ab7002 dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 79.3 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.203 | 94.63/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.212 | 46.84/46.83 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.234 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.228 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.5625 over a 600.0 s budget; final accuracy 0.7312
- time to target 0.7: 412.3 s
- accepted updates per client: {'0': 14, '1': 14, '2': 13, '3': 13}
- traffic: down 372.7 MB (method extras 0.0), up 366.0 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=14), c1 mean 0.0 / p95 0 / max 0 (n=14), c2 mean 0.0 / p95 0 / max 0 (n=13), c3 mean 0.0 / p95 0 / max 0 (n=13)
- rejected updates by reason: {'stopped': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 93.86 ms = 1.0x (1.0x), c1 177.24 ms = 1.888x (2.0x), c2 569.04 ms = 6.062x (4.0x), c3 1202.78 ms = 12.814x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 78.3 | 0.3270 | 1.9621 |
| 2 | 119.7 | 0.4444 | 1.5173 |
| 3 | 161.6 | 0.4728 | 1.2664 |
| 4 | 203.3 | 0.6258 | 1.0626 |
| 5 | 245.1 | 0.6538 | 0.9950 |
| 6 | 286.5 | 0.6386 | 0.9414 |
| 7 | 328.6 | 0.6746 | 0.8707 |
| 8 | 370.3 | 0.6842 | 0.8292 |
| 9 | 412.3 | 0.7152 | 0.7725 |
| 10 | 454.3 | 0.7046 | 0.7867 |
| 11 | 495.9 | 0.7260 | 0.7209 |
| 12 | 537.7 | 0.7418 | 0.7064 |
| 13 | 579.9 | 0.7312 | 0.7113 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 14 | 0.60 | 0.00 | 2.35 | 0.59 | 3.55 | 38.13 |
| c1 | 14 | 1.19 | 0.00 | 4.43 | 1.19 | 6.81 | 35.54 |
| c2 | 13 | 2.91 | 0.00 | 14.23 | 2.89 | 20.03 | 22.00 |
| c3 | 13 | 5.80 | 0.00 | 30.07 | 5.78 | 41.73 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 94 | 72.85 |
| c1 | 2.0 | 1.89 | 177 | 140.84 |
| c2 | 4.0 | 6.06 | 569 | 293.94 |
| c3 | 8.0 | 12.81 | 1203 | 579.97 |

Round time: {'median': 41.742, 'min': 41.337, 'max': 78.254}; aggregation: {'median': 0.0643, 'total': 0.814}
Predicted healthy round (emu/runlength.py): 26.449 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 56, 'accepted': 54, 'commits': 13, 'leaves': 4, 'rejected_stopped': 1}
- traffic: sent 372.7 MB, received 366.0 MB
- peak memory (MB): clients {'c0': 313.8, 'c1': 319.5, 'c2': 321.7, 'c3': 319.3}, server 512.7
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.495 cores, max 0.975; top claude-desktop 0.248, cinnamon 0.096, Xorg 0.08, claude 0.026, mintreport-tray 0.018

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
