# Run 20261203-233824_p3_dev_fednova_a100_stable-homogeneous-a100_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=100; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 43; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.162 | 94.62/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.268 | 46.82/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.285 | 18.25/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.252 | 8.78/8.74 |

## Metrics (fl/metrics.py)

- strategy: fednova; accuracy-time area 0.7558 over a 600.0 s budget; final accuracy 0.8504
- time to target 0.7: 91.3 s
- accepted updates per client: {'0': 44, '1': 44, '2': 44, '3': 43}
- traffic: down 1171.1 MB (method extras 0.0), up 1164.5 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 104.67 ms = 1.356x (1.0x), c1 71.36 ms = 0.925x (1.0x), c2 82.97 ms = 1.075x (1.0x), c3 63.9 ms = 0.828x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 18.5 | 0.3632 | 1.9139 |
| 2 | 33.2 | 0.5866 | 1.1807 |
| 3 | 47.8 | 0.5828 | 1.0785 |
| 4 | 62.2 | 0.6780 | 0.8791 |
| 5 | 76.6 | 0.6836 | 0.8350 |
| 6 | 91.3 | 0.7232 | 0.7591 |
| 7 | 105.7 | 0.7272 | 0.7358 |
| 8 | 120.3 | 0.7474 | 0.7077 |
| 9 | 134.7 | 0.7542 | 0.6762 |
| 10 | 149.5 | 0.7480 | 0.6780 |
| 11 | 162.9 | 0.7524 | 0.6571 |
| 12 | 176.2 | 0.7708 | 0.6256 |
| 13 | 189.5 | 0.7706 | 0.6125 |
| 14 | 202.9 | 0.7752 | 0.6030 |
| 15 | 216.3 | 0.7766 | 0.6020 |
| 16 | 229.5 | 0.7742 | 0.6038 |
| 17 | 242.9 | 0.7822 | 0.5715 |
| 18 | 256.1 | 0.7892 | 0.5579 |
| 19 | 269.4 | 0.7910 | 0.5521 |
| 20 | 282.7 | 0.7996 | 0.5476 |
| 21 | 296.0 | 0.8088 | 0.5290 |
| 22 | 309.2 | 0.8112 | 0.5251 |
| 23 | 322.6 | 0.8186 | 0.5136 |
| 24 | 335.9 | 0.8058 | 0.5163 |
| 25 | 349.2 | 0.8196 | 0.5063 |
| 26 | 362.4 | 0.8232 | 0.4939 |
| 27 | 375.7 | 0.8134 | 0.4974 |
| 28 | 388.9 | 0.8112 | 0.5044 |
| 29 | 402.2 | 0.8200 | 0.4834 |
| 30 | 415.5 | 0.8214 | 0.4799 |
| 31 | 428.8 | 0.8322 | 0.4798 |
| 32 | 442.1 | 0.8374 | 0.4592 |
| 33 | 455.4 | 0.8340 | 0.4606 |
| 34 | 468.7 | 0.8356 | 0.4531 |
| 35 | 482.0 | 0.8384 | 0.4547 |
| 36 | 495.2 | 0.8348 | 0.4615 |
| 37 | 508.5 | 0.8274 | 0.4690 |
| 38 | 521.9 | 0.8304 | 0.4572 |
| 39 | 535.1 | 0.8460 | 0.4416 |
| 40 | 548.4 | 0.8474 | 0.4350 |
| 41 | 561.7 | 0.8428 | 0.4409 |
| 42 | 575.0 | 0.8398 | 0.4433 |
| 43 | 588.3 | 0.8504 | 0.4279 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 44 | 0.59 | 0.00 | 2.62 | 0.59 | 3.80 | 9.52 |
| c1 | 44 | 1.18 | 0.00 | 1.78 | 1.18 | 4.15 | 9.09 |
| c2 | 44 | 2.90 | 0.00 | 2.07 | 2.88 | 7.87 | 5.46 |
| c3 | 43 | 5.80 | 0.00 | 1.60 | 5.76 | 13.18 | 0.12 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.26 | 105 | 78.29 |
| c1 | 1.0 | 0.86 | 71 | 79.24 |
| c2 | 1.0 | 1.00 | 83 | 79.71 |
| c3 | 1.0 | 0.77 | 64 | 78.57 |

Round time: {'median': 13.188, 'min': 13.123, 'max': 18.244}; aggregation: {'median': 0.1156, 'total': 5.537}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 176, 'accepted': 175, 'commits': 43, 'leaves': 3}
- traffic: sent 1171.1 MB, received 1164.5 MB
- peak memory (MB): clients {'c0': 357.8, 'c1': 338.7, 'c2': 332.8, 'c3': 332.5}, server 580.6

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
