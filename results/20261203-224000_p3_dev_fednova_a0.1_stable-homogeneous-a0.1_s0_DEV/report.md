# Run 20261203-224000_p3_dev_fednova_a0.1_stable-homogeneous-a0.1_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 44; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.177 | 94.67/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.212 | 46.84/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.275 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.23 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fednova; accuracy-time area 0.6977 over a 600.0 s budget; final accuracy 0.8062
- time to target 0.7: 148.3 s
- accepted updates per client: {'0': 45, '1': 45, '2': 45, '3': 44}
- traffic: down 1197.8 MB (method extras 0.0), up 1191.1 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 91.99 ms = 1.357x (1.0x), c1 65.55 ms = 0.967x (1.0x), c2 70.01 ms = 1.033x (1.0x), c3 64.36 ms = 0.95x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 14.9 | 0.3934 | 1.8719 |
| 2 | 28.2 | 0.5296 | 1.3616 |
| 3 | 41.5 | 0.5426 | 1.1750 |
| 4 | 54.9 | 0.5912 | 1.0910 |
| 5 | 68.3 | 0.5646 | 1.0072 |
| 6 | 81.6 | 0.6032 | 0.9976 |
| 7 | 95.0 | 0.6108 | 0.9691 |
| 8 | 108.3 | 0.6450 | 0.9079 |
| 9 | 121.6 | 0.6790 | 0.8891 |
| 10 | 135.0 | 0.6420 | 0.8412 |
| 11 | 148.3 | 0.7040 | 0.8059 |
| 12 | 161.6 | 0.6466 | 0.8561 |
| 13 | 174.9 | 0.6974 | 0.7748 |
| 14 | 188.2 | 0.6634 | 0.7792 |
| 15 | 201.6 | 0.7110 | 0.7432 |
| 16 | 214.9 | 0.6836 | 0.7506 |
| 17 | 228.3 | 0.7242 | 0.7037 |
| 18 | 241.6 | 0.7160 | 0.7124 |
| 19 | 255.0 | 0.7502 | 0.6861 |
| 20 | 268.4 | 0.7264 | 0.6921 |
| 21 | 281.6 | 0.7374 | 0.6747 |
| 22 | 295.0 | 0.7472 | 0.6562 |
| 23 | 308.4 | 0.7406 | 0.6526 |
| 24 | 321.7 | 0.7394 | 0.6460 |
| 25 | 335.1 | 0.7552 | 0.6423 |
| 26 | 348.5 | 0.7466 | 0.6410 |
| 27 | 361.8 | 0.7640 | 0.6376 |
| 28 | 375.1 | 0.7478 | 0.6400 |
| 29 | 388.5 | 0.7488 | 0.6365 |
| 30 | 401.8 | 0.7606 | 0.6252 |
| 31 | 415.1 | 0.7632 | 0.6105 |
| 32 | 428.5 | 0.7514 | 0.6100 |
| 33 | 441.8 | 0.7802 | 0.6054 |
| 34 | 455.3 | 0.7624 | 0.6106 |
| 35 | 468.7 | 0.7822 | 0.5988 |
| 36 | 482.1 | 0.7884 | 0.5804 |
| 37 | 495.5 | 0.7848 | 0.5715 |
| 38 | 508.8 | 0.8036 | 0.5543 |
| 39 | 522.2 | 0.7958 | 0.5571 |
| 40 | 535.5 | 0.7900 | 0.5697 |
| 41 | 548.7 | 0.7992 | 0.5451 |
| 42 | 562.0 | 0.8072 | 0.5533 |
| 43 | 575.3 | 0.7808 | 0.5813 |
| 44 | 588.8 | 0.8062 | 0.5323 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.59 | 0.00 | 2.30 | 0.59 | 3.48 | 10.13 |
| c1 | 45 | 1.18 | 0.00 | 1.64 | 1.17 | 3.99 | 9.34 |
| c2 | 45 | 2.90 | 0.00 | 1.75 | 2.89 | 7.55 | 5.79 |
| c3 | 44 | 5.80 | 0.00 | 1.61 | 5.76 | 13.19 | 0.15 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.31 | 92 | 78.29 |
| c1 | 1.0 | 0.94 | 66 | 79.24 |
| c2 | 1.0 | 1.00 | 70 | 79.71 |
| c3 | 1.0 | 0.92 | 64 | 78.57 |

Round time: {'median': 13.194, 'min': 13.119, 'max': 14.775}; aggregation: {'median': 0.1446, 'total': 6.33}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 180, 'accepted': 179, 'commits': 44, 'leaves': 3}
- traffic: sent 1197.8 MB, received 1191.1 MB
- peak memory (MB): clients {'c0': 336.1, 'c1': 323.8, 'c2': 340.1, 'c3': 336.3}, server 559.3

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
