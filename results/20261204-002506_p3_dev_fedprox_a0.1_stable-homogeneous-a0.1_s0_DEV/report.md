# Run 20261204-002506_p3_dev_fedprox_a0.1_stable-homogeneous-a0.1_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 44; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.297 | 94.67/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.173 | 46.83/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.157 | 18.28/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.156 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.6972 over a 600.0 s budget; final accuracy 0.8050
- time to target 0.7: 148.8 s
- accepted updates per client: {'0': 45, '1': 45, '2': 45, '3': 44}
- traffic: down 1197.8 MB (method extras 0.0), up 1191.1 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 109.29 ms = 1.305x (1.0x), c1 90.06 ms = 1.075x (1.0x), c2 77.47 ms = 0.925x (1.0x), c3 66.25 ms = 0.791x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.3 | 0.3936 | 1.8728 |
| 2 | 29.0 | 0.5314 | 1.3581 |
| 3 | 42.4 | 0.5410 | 1.1756 |
| 4 | 55.6 | 0.5914 | 1.0927 |
| 5 | 69.0 | 0.5646 | 1.0059 |
| 6 | 82.3 | 0.5970 | 1.0007 |
| 7 | 95.6 | 0.6118 | 0.9694 |
| 8 | 108.8 | 0.6400 | 0.9096 |
| 9 | 122.2 | 0.6778 | 0.8873 |
| 10 | 135.4 | 0.6396 | 0.8427 |
| 11 | 148.8 | 0.7056 | 0.8061 |
| 12 | 162.1 | 0.6478 | 0.8573 |
| 13 | 175.4 | 0.7000 | 0.7734 |
| 14 | 188.7 | 0.6616 | 0.7788 |
| 15 | 201.9 | 0.7130 | 0.7415 |
| 16 | 215.3 | 0.6858 | 0.7490 |
| 17 | 228.7 | 0.7272 | 0.7022 |
| 18 | 242.0 | 0.7182 | 0.7161 |
| 19 | 255.3 | 0.7472 | 0.6874 |
| 20 | 268.6 | 0.7260 | 0.6903 |
| 21 | 281.8 | 0.7366 | 0.6744 |
| 22 | 295.1 | 0.7486 | 0.6559 |
| 23 | 308.4 | 0.7412 | 0.6518 |
| 24 | 321.8 | 0.7394 | 0.6467 |
| 25 | 335.2 | 0.7566 | 0.6424 |
| 26 | 348.5 | 0.7438 | 0.6432 |
| 27 | 361.8 | 0.7624 | 0.6389 |
| 28 | 375.1 | 0.7474 | 0.6392 |
| 29 | 388.4 | 0.7514 | 0.6379 |
| 30 | 401.7 | 0.7634 | 0.6211 |
| 31 | 415.0 | 0.7648 | 0.6105 |
| 32 | 428.4 | 0.7530 | 0.6071 |
| 33 | 441.6 | 0.7806 | 0.6057 |
| 34 | 455.0 | 0.7640 | 0.6080 |
| 35 | 468.3 | 0.7790 | 0.6005 |
| 36 | 481.6 | 0.7914 | 0.5805 |
| 37 | 494.9 | 0.7840 | 0.5718 |
| 38 | 508.2 | 0.8032 | 0.5549 |
| 39 | 521.5 | 0.7960 | 0.5564 |
| 40 | 534.8 | 0.7884 | 0.5707 |
| 41 | 548.4 | 0.8000 | 0.5467 |
| 42 | 562.0 | 0.8054 | 0.5550 |
| 43 | 575.5 | 0.7818 | 0.5808 |
| 44 | 589.2 | 0.8050 | 0.5328 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.59 | 0.00 | 2.73 | 0.59 | 3.95 | 9.42 |
| c1 | 45 | 1.18 | 0.00 | 2.25 | 1.17 | 4.62 | 8.96 |
| c2 | 45 | 2.90 | 0.00 | 1.94 | 2.88 | 7.74 | 5.57 |
| c3 | 44 | 5.79 | 0.00 | 1.66 | 5.77 | 13.26 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.21 | 109 | 78.29 |
| c1 | 1.0 | 1.00 | 90 | 79.24 |
| c2 | 1.0 | 0.86 | 77 | 79.71 |
| c3 | 1.0 | 0.74 | 66 | 78.57 |

Round time: {'median': 13.261, 'min': 13.157, 'max': 15.149}; aggregation: {'median': 0.0422, 'total': 2.532}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 180, 'accepted': 179, 'commits': 44, 'leaves': 3}
- traffic: sent 1197.8 MB, received 1191.1 MB
- peak memory (MB): clients {'c0': 356.6, 'c1': 338.9, 'c2': 348.2, 'c3': 347.1}, server 566.6

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
