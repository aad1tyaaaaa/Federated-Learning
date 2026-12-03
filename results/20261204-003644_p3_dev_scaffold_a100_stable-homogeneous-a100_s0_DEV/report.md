# Run 20261204-003644_p3_dev_scaffold_a100_stable-homogeneous-a100_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=100; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 23; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 75.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.2 | 94.41/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.21 | 46.83/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.225 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.244 | 8.78/8.73 |

## Metrics (fl/metrics.py)

- strategy: scaffold; accuracy-time area 0.7051 over a 600.0 s budget; final accuracy 0.8176
- time to target 0.7: 151.7 s
- accepted updates per client: {'0': 24, '1': 24, '2': 24, '3': 23}
- traffic: down 1277.6 MB (method extras 638.7), up 1264.3 MB (extras 632.1)
- achieved slowdown (in-run ms/step; target): c0 119.58 ms = 1.547x (1.0x), c1 80.29 ms = 1.039x (1.0x), c2 74.27 ms = 0.961x (1.0x), c3 72.55 ms = 0.939x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 27.0 | 0.3712 | 1.9141 |
| 2 | 52.0 | 0.5978 | 1.1769 |
| 3 | 76.9 | 0.5786 | 1.0777 |
| 4 | 101.8 | 0.6780 | 0.8817 |
| 5 | 126.8 | 0.6820 | 0.8417 |
| 6 | 151.7 | 0.7240 | 0.7654 |
| 7 | 176.5 | 0.7224 | 0.7374 |
| 8 | 201.4 | 0.7470 | 0.7115 |
| 9 | 226.5 | 0.7506 | 0.6765 |
| 10 | 251.3 | 0.7478 | 0.6815 |
| 11 | 276.3 | 0.7564 | 0.6552 |
| 12 | 301.8 | 0.7706 | 0.6263 |
| 13 | 330.2 | 0.7704 | 0.6130 |
| 14 | 355.0 | 0.7736 | 0.6036 |
| 15 | 379.9 | 0.7748 | 0.5991 |
| 16 | 404.7 | 0.7730 | 0.6037 |
| 17 | 429.7 | 0.7814 | 0.5726 |
| 18 | 454.6 | 0.7876 | 0.5602 |
| 19 | 479.5 | 0.7904 | 0.5517 |
| 20 | 504.3 | 0.8008 | 0.5469 |
| 21 | 529.2 | 0.8070 | 0.5295 |
| 22 | 554.2 | 0.8088 | 0.5257 |
| 23 | 579.1 | 0.8176 | 0.5133 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 24 | 1.16 | 0.01 | 2.99 | 1.16 | 5.42 | 19.57 |
| c1 | 24 | 2.32 | 0.01 | 2.01 | 2.29 | 6.72 | 18.18 |
| c2 | 24 | 5.74 | 0.01 | 1.86 | 5.68 | 13.35 | 11.61 |
| c3 | 23 | 11.43 | 0.01 | 1.81 | 11.35 | 24.67 | 0.23 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.49 | 120 | 78.29 |
| c1 | 1.0 | 1.00 | 80 | 79.24 |
| c2 | 1.0 | 0.93 | 74 | 79.71 |
| c3 | 1.0 | 0.90 | 73 | 78.57 |

Round time: {'median': 24.745, 'min': 24.682, 'max': 28.244}; aggregation: {'median': 0.1383, 'total': 3.318}
Predicted healthy round (emu/runlength.py): 25.12 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 96, 'accepted': 95, 'commits': 23, 'leaves': 3}
- traffic: sent 1277.6 MB, received 1264.3 MB
- peak memory (MB): clients {'c0': 412.1, 'c1': 389.9, 'c2': 389.9, 'c3': 392.4}, server 665.7

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
