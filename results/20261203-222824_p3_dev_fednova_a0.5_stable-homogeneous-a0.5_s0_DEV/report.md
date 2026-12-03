# Run 20261203-222824_p3_dev_fednova_a0.5_stable-homogeneous-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 44; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.201 | 94.6/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.124 | 46.82/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.221 | 18.26/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.223 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fednova; accuracy-time area 0.7249 over a 600.0 s budget; final accuracy 0.8092
- time to target 0.7: 121.3 s
- accepted updates per client: {'0': 45, '1': 45, '2': 45, '3': 44}
- traffic: down 1197.8 MB (method extras 0.0), up 1191.1 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 104.05 ms = 1.299x (1.0x), c1 82.02 ms = 1.024x (1.0x), c2 78.18 ms = 0.976x (1.0x), c3 64.63 ms = 0.807x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 14.9 | 0.3270 | 1.9621 |
| 2 | 28.2 | 0.4444 | 1.5173 |
| 3 | 41.5 | 0.4728 | 1.2664 |
| 4 | 54.8 | 0.6286 | 1.0607 |
| 5 | 68.1 | 0.6518 | 0.9978 |
| 6 | 81.4 | 0.6376 | 0.9438 |
| 7 | 94.7 | 0.6770 | 0.8693 |
| 8 | 108.0 | 0.6836 | 0.8312 |
| 9 | 121.3 | 0.7154 | 0.7748 |
| 10 | 134.6 | 0.7050 | 0.7858 |
| 11 | 148.0 | 0.7268 | 0.7210 |
| 12 | 161.3 | 0.7406 | 0.7072 |
| 13 | 174.6 | 0.7316 | 0.7103 |
| 14 | 187.9 | 0.7478 | 0.6955 |
| 15 | 201.2 | 0.7472 | 0.6845 |
| 16 | 214.4 | 0.7500 | 0.6782 |
| 17 | 228.0 | 0.7486 | 0.6692 |
| 18 | 241.2 | 0.7658 | 0.6355 |
| 19 | 254.5 | 0.7636 | 0.6323 |
| 20 | 267.8 | 0.7734 | 0.6195 |
| 21 | 281.2 | 0.7828 | 0.5975 |
| 22 | 294.6 | 0.7708 | 0.6057 |
| 23 | 307.9 | 0.7546 | 0.6424 |
| 24 | 321.2 | 0.7764 | 0.6007 |
| 25 | 334.6 | 0.7864 | 0.5776 |
| 26 | 347.9 | 0.7792 | 0.5908 |
| 27 | 361.3 | 0.7908 | 0.5628 |
| 28 | 374.6 | 0.7804 | 0.5800 |
| 29 | 388.1 | 0.7930 | 0.5489 |
| 30 | 401.3 | 0.7942 | 0.5492 |
| 31 | 414.6 | 0.7960 | 0.5431 |
| 32 | 428.2 | 0.7984 | 0.5355 |
| 33 | 441.5 | 0.8036 | 0.5213 |
| 34 | 455.3 | 0.7966 | 0.5359 |
| 35 | 468.6 | 0.8036 | 0.5202 |
| 36 | 481.9 | 0.7946 | 0.5452 |
| 37 | 495.3 | 0.8050 | 0.5168 |
| 38 | 508.6 | 0.8162 | 0.5085 |
| 39 | 521.9 | 0.8058 | 0.5118 |
| 40 | 535.2 | 0.8174 | 0.5038 |
| 41 | 548.6 | 0.8060 | 0.5101 |
| 42 | 561.9 | 0.8186 | 0.4840 |
| 43 | 575.8 | 0.8072 | 0.5166 |
| 44 | 589.3 | 0.8092 | 0.5038 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.59 | 0.00 | 2.60 | 0.59 | 3.80 | 9.57 |
| c1 | 45 | 1.18 | 0.00 | 2.05 | 1.17 | 4.41 | 8.97 |
| c2 | 45 | 2.91 | 0.00 | 1.96 | 2.89 | 7.75 | 5.56 |
| c3 | 44 | 5.81 | 0.00 | 1.62 | 5.76 | 13.20 | 0.12 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.27 | 104 | 78.29 |
| c1 | 1.0 | 1.00 | 82 | 79.24 |
| c2 | 1.0 | 0.95 | 78 | 79.71 |
| c3 | 1.0 | 0.79 | 65 | 78.57 |

Round time: {'median': 13.21, 'min': 13.141, 'max': 14.805}; aggregation: {'median': 0.1159, 'total': 5.132}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 180, 'accepted': 179, 'commits': 44, 'leaves': 3}
- traffic: sent 1197.8 MB, received 1191.1 MB
- peak memory (MB): clients {'c0': 332.3, 'c1': 333.0, 'c2': 332.4, 'c3': 333.7}, server 535.2

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
