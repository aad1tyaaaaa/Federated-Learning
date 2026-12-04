# Run 20261204-154217_p5_dev_fedavg_wait_moderate_moderate-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=moderate, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 9; wall clock: 601.0 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout none s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms±1.25 loss 1.0% 100Mbit] down[5ms±1.25 loss 1.0% 100Mbit] | 10.262 | 44.9/16.77 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms±2.5 loss 1.0% 50Mbit] down[10ms±2.5 loss 1.0% 50Mbit] | 19.331 | 19.42/22.01 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms±5.0 loss 1.0% 20Mbit] down[20ms±5.0 loss 1.0% 20Mbit] | 40.794 | 6.2/11.18 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms±10.0 loss 1.0% 10Mbit] down[40ms±10.0 loss 1.0% 10Mbit] | 81.275 | 1.36/3.49 |

## Metrics (fl/metrics.py)

- strategy: fedavg_wait; accuracy-time area 0.5130 over a 600.0 s budget; final accuracy 0.7152
- time to target 0.7: 584.4 s
- accepted updates per client: {'0': 10, '1': 10, '2': 9, '3': 9}
- traffic: down 259.6 MB (method extras 0.0), up 252.9 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=10), c1 mean 0.0 / p95 0 / max 0 (n=10), c2 mean 0.0 / p95 0 / max 0 (n=9), c3 mean 0.0 / p95 0 / max 0 (n=9)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 71.49 ms = 0.997x (1.0x), c1 71.85 ms = 1.003x (1.0x), c2 307.46 ms = 4.29x (2.0x), c3 630.78 ms = 8.802x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 82.3 | 0.3270 | 1.9621 |
| 2 | 142.6 | 0.4444 | 1.5173 |
| 3 | 212.5 | 0.4728 | 1.2664 |
| 4 | 275.4 | 0.6258 | 1.0626 |
| 5 | 339.6 | 0.6538 | 0.9950 |
| 6 | 398.8 | 0.6386 | 0.9414 |
| 7 | 459.8 | 0.6746 | 0.8707 |
| 8 | 517.6 | 0.6842 | 0.8292 |
| 9 | 584.4 | 0.7152 | 0.7725 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 10 | 2.98 | 0.00 | 1.79 | 2.43 | 7.30 | 54.78 |
| c1 | 10 | 5.18 | 0.00 | 1.80 | 5.70 | 12.20 | 50.24 |
| c2 | 9 | 12.09 | 0.00 | 7.69 | 11.74 | 31.80 | 31.35 |
| c3 | 9 | 22.45 | 0.00 | 15.77 | 25.28 | 62.84 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.99 | 71 | 78.85 |
| c1 | 1.0 | 1.00 | 72 | 79.09 |
| c2 | 2.0 | 4.28 | 307 | 158.56 |
| c3 | 4.0 | 8.78 | 631 | 327.11 |

Round time: {'median': 62.843, 'min': 57.774, 'max': 82.202}; aggregation: {'median': 0.0553, 'total': 0.503}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 40, 'accepted': 38, 'commits': 9, 'leaves': 3}
- traffic: sent 259.6 MB, received 252.9 MB
- peak memory (MB): clients {'c0': 314.9, 'c1': 316.6, 'c2': 321.7}, server 511.0
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.537 cores, max 1.117; top claude-desktop 0.246, cinnamon 0.134, Xorg 0.083, claude 0.025, mintreport-tray 0.017

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
