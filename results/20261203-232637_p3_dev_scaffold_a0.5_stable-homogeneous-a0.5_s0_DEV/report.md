# Run 20261203-232637_p3_dev_scaffold_a0.5_stable-homogeneous-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 22; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 75.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.234 | 94.64/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.312 | 46.78/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.276 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.284 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: scaffold; accuracy-time area 0.6684 over a 600.0 s budget; final accuracy 0.7908
- time to target 0.7: 211.8 s
- accepted updates per client: {'0': 23, '1': 23, '2': 23, '3': 22}
- traffic: down 1224.4 MB (method extras 612.1), up 1224.4 MB (extras 612.1)
- achieved slowdown (in-run ms/step; target): c0 152.78 ms = 1.14x (1.0x), c1 151.75 ms = 1.132x (1.0x), c2 116.35 ms = 0.868x (1.0x), c3 110.06 ms = 0.821x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 29.9 | 0.3010 | 1.9659 |
| 2 | 56.2 | 0.4580 | 1.5400 |
| 3 | 82.4 | 0.5000 | 1.2443 |
| 4 | 108.1 | 0.6104 | 1.0582 |
| 5 | 134.2 | 0.6854 | 0.9548 |
| 6 | 160.0 | 0.6588 | 0.8877 |
| 7 | 185.7 | 0.6544 | 0.8425 |
| 8 | 211.8 | 0.7100 | 0.7885 |
| 9 | 237.8 | 0.7354 | 0.7273 |
| 10 | 263.7 | 0.7356 | 0.7250 |
| 11 | 289.9 | 0.7482 | 0.6704 |
| 12 | 316.0 | 0.7462 | 0.6649 |
| 13 | 341.9 | 0.7516 | 0.6695 |
| 14 | 367.8 | 0.7594 | 0.6391 |
| 15 | 393.5 | 0.7680 | 0.6316 |
| 16 | 419.4 | 0.7654 | 0.6395 |
| 17 | 445.4 | 0.7686 | 0.6193 |
| 18 | 471.3 | 0.7702 | 0.6017 |
| 19 | 497.5 | 0.7848 | 0.5755 |
| 20 | 523.4 | 0.7964 | 0.5802 |
| 21 | 549.3 | 0.7974 | 0.5572 |
| 22 | 575.2 | 0.7908 | 0.5645 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 23 | 1.18 | 0.01 | 3.82 | 1.18 | 6.29 | 19.61 |
| c1 | 23 | 2.34 | 0.01 | 3.79 | 2.32 | 8.61 | 17.33 |
| c2 | 23 | 5.75 | 0.02 | 2.91 | 5.69 | 14.45 | 11.35 |
| c3 | 22 | 11.45 | 0.01 | 2.75 | 11.37 | 25.65 | 0.31 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.01 | 153 | 78.29 |
| c1 | 1.0 | 1.00 | 152 | 79.24 |
| c2 | 1.0 | 0.77 | 116 | 79.71 |
| c3 | 1.0 | 0.73 | 110 | 78.57 |

Round time: {'median': 25.773, 'min': 25.5, 'max': 29.49}; aggregation: {'median': 0.188, 'total': 4.293}
Predicted healthy round (emu/runlength.py): 25.12 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 92, 'accepted': 91, 'commits': 22, 'leaves': 4, 'rejected_stopped': 1}
- traffic: sent 1224.4 MB, received 1224.4 MB
- peak memory (MB): clients {'c0': 384.8, 'c1': 384.4, 'c2': 391.5, 'c3': 381.7}, server 642.9

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
