# Run 20261204-053102_p4_dev_fedavg_wait_mild_stable-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 21; wall clock: 601.0 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout none s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.216 | 94.69/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.212 | 46.52/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.241 | 18.26/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.248 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg_wait; accuracy-time area 0.6345 over a 600.0 s budget; final accuracy 0.7820
- time to target 0.7: 264.1 s
- accepted updates per client: {'0': 22, '1': 22, '2': 21, '3': 21}
- traffic: down 585.6 MB (method extras 0.0), up 572.3 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=22), c1 mean 0.0 / p95 0 / max 0 (n=22), c2 mean 0.0 / p95 0 / max 0 (n=21), c3 mean 0.0 / p95 0 / max 0 (n=21)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 105.94 ms = 1.127x (1.0x), c1 82.13 ms = 0.873x (1.0x), c2 278.99 ms = 2.967x (2.0x), c3 622.77 ms = 6.623x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 46.1 | 0.3270 | 1.9621 |
| 2 | 73.5 | 0.4444 | 1.5173 |
| 3 | 100.6 | 0.4728 | 1.2664 |
| 4 | 127.9 | 0.6258 | 1.0626 |
| 5 | 155.1 | 0.6538 | 0.9950 |
| 6 | 182.3 | 0.6386 | 0.9414 |
| 7 | 209.5 | 0.6746 | 0.8707 |
| 8 | 236.9 | 0.6842 | 0.8292 |
| 9 | 264.1 | 0.7152 | 0.7725 |
| 10 | 291.4 | 0.7046 | 0.7867 |
| 11 | 318.6 | 0.7260 | 0.7209 |
| 12 | 345.8 | 0.7418 | 0.7064 |
| 13 | 373.0 | 0.7312 | 0.7113 |
| 14 | 400.6 | 0.7464 | 0.6946 |
| 15 | 427.7 | 0.7470 | 0.6843 |
| 16 | 455.0 | 0.7498 | 0.6790 |
| 17 | 482.1 | 0.7494 | 0.6701 |
| 18 | 509.6 | 0.7664 | 0.6346 |
| 19 | 536.7 | 0.7636 | 0.6333 |
| 20 | 564.0 | 0.7738 | 0.6192 |
| 21 | 591.1 | 0.7820 | 0.5976 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 22 | 0.60 | 0.00 | 2.65 | 0.59 | 3.85 | 23.82 |
| c1 | 22 | 1.19 | 0.00 | 2.05 | 1.18 | 4.43 | 22.83 |
| c2 | 21 | 2.91 | 0.00 | 6.97 | 2.90 | 12.79 | 14.62 |
| c3 | 21 | 5.80 | 0.00 | 15.57 | 5.77 | 27.15 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 106 | 78.85 |
| c1 | 1.0 | 0.78 | 82 | 79.09 |
| c2 | 2.0 | 2.63 | 279 | 158.56 |
| c3 | 4.0 | 5.88 | 623 | 327.11 |

Round time: {'median': 27.153, 'min': 27.023, 'max': 46.041}; aggregation: {'median': 0.0641, 'total': 1.343}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 88, 'accepted': 86, 'commits': 21, 'leaves': 4}
- traffic: sent 585.6 MB, received 572.3 MB
- peak memory (MB): clients {'c0': 321.2, 'c1': 326.8, 'c2': 321.5, 'c3': 325.9}, server 518.2
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.477 cores, max 0.979; top claude-desktop 0.243, cinnamon 0.095, Xorg 0.079, mintreport-tray 0.017, claude 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
