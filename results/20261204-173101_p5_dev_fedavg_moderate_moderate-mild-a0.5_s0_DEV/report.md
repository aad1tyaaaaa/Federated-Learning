# Run 20261204-173101_p5_dev_fedavg_moderate_moderate-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=moderate, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 8; wall clock: 601.0 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 206.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms±1.25 loss 1.0% 100Mbit] down[5ms±1.25 loss 1.0% 100Mbit] | 10.318 | 50.49/37.74 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms±2.5 loss 1.0% 50Mbit] down[10ms±2.5 loss 1.0% 50Mbit] | 19.44 | 19.39/25.86 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms±5.0 loss 1.0% 20Mbit] down[20ms±5.0 loss 1.0% 20Mbit] | 39.928 | 4.47/15.03 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms±10.0 loss 1.0% 10Mbit] down[40ms±10.0 loss 1.0% 10Mbit] | 82.459 | 1.36/3.84 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.5058 over a 600.0 s budget; final accuracy 0.6842
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 9, '1': 9, '2': 9, '3': 8}
- traffic: down 239.6 MB (method extras 0.0), up 239.6 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=9), c1 mean 0.0 / p95 0 / max 0 (n=9), c2 mean 0.0 / p95 0 / max 0 (n=9), c3 mean 0.0 / p95 0 / max 0 (n=8)
- rejected updates by reason: {'stopped': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.73 ms = 1.003x (1.0x), c1 72.24 ms = 0.997x (1.0x), c2 317.24 ms = 4.377x (2.0x), c3 635.17 ms = 8.763x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 88.1 | 0.3270 | 1.9621 |
| 2 | 149.5 | 0.4444 | 1.5173 |
| 3 | 218.3 | 0.4728 | 1.2664 |
| 4 | 284.4 | 0.6258 | 1.0626 |
| 5 | 345.5 | 0.6538 | 0.9950 |
| 6 | 408.1 | 0.6386 | 0.9414 |
| 7 | 471.6 | 0.6746 | 0.8707 |
| 8 | 533.9 | 0.6842 | 0.8292 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 9 | 2.53 | 0.00 | 1.82 | 2.28 | 6.70 | 56.02 |
| c1 | 9 | 6.78 | 0.00 | 1.81 | 6.69 | 14.85 | 47.24 |
| c2 | 9 | 11.38 | 0.00 | 7.93 | 12.59 | 31.98 | 31.21 |
| c3 | 8 | 23.72 | 0.00 | 15.88 | 24.16 | 62.98 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 73 | 78.85 |
| c1 | 1.0 | 0.99 | 72 | 79.09 |
| c2 | 2.0 | 4.36 | 317 | 158.56 |
| c3 | 4.0 | 8.73 | 635 | 327.11 |

Round time: {'median': 62.988, 'min': 61.088, 'max': 88.017}; aggregation: {'median': 0.0661, 'total': 0.523}
Predicted healthy round (emu/runlength.py): 68.795 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 36, 'accepted': 35, 'commits': 8, 'leaves': 4, 'rejected_stopped': 1}
- traffic: sent 239.6 MB, received 239.6 MB
- peak memory (MB): clients {'c0': 314.9, 'c1': 317.6, 'c2': 317.8, 'c3': 314.5}, server 512.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.549 cores, max 1.687; top claude-desktop 0.261, cinnamon 0.128, Xorg 0.081, claude 0.033, mintreport-tray 0.017

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
