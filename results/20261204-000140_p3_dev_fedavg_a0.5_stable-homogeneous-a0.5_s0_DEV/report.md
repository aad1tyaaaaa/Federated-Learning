# Run 20261204-000140_p3_dev_fedavg_a0.5_stable-homogeneous-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 43; wall clock: 605.4 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.178 | 94.67/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.254 | 46.83/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.277 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.265 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.7236 over a 600.0 s budget; final accuracy 0.8064
- time to target 0.7: 123.2 s
- accepted updates per client: {'0': 43, '1': 43, '2': 43, '3': 43}
- traffic: down 1171.1 MB (method extras 0.0), up 1144.5 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 118.44 ms = 1.082x (1.0x), c1 113.51 ms = 1.037x (1.0x), c2 105.45 ms = 0.963x (1.0x), c3 82.14 ms = 0.75x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.0 | 0.3270 | 1.9621 |
| 2 | 28.2 | 0.4444 | 1.5173 |
| 3 | 41.4 | 0.4728 | 1.2664 |
| 4 | 54.6 | 0.6258 | 1.0626 |
| 5 | 69.0 | 0.6538 | 0.9950 |
| 6 | 82.7 | 0.6386 | 0.9414 |
| 7 | 96.3 | 0.6746 | 0.8707 |
| 8 | 109.6 | 0.6842 | 0.8292 |
| 9 | 123.2 | 0.7152 | 0.7725 |
| 10 | 136.9 | 0.7046 | 0.7867 |
| 11 | 150.2 | 0.7260 | 0.7209 |
| 12 | 163.4 | 0.7418 | 0.7064 |
| 13 | 176.6 | 0.7312 | 0.7113 |
| 14 | 189.8 | 0.7464 | 0.6946 |
| 15 | 203.0 | 0.7470 | 0.6843 |
| 16 | 216.7 | 0.7498 | 0.6790 |
| 17 | 230.9 | 0.7494 | 0.6701 |
| 18 | 244.5 | 0.7664 | 0.6346 |
| 19 | 258.2 | 0.7636 | 0.6333 |
| 20 | 273.4 | 0.7738 | 0.6192 |
| 21 | 288.5 | 0.7820 | 0.5976 |
| 22 | 303.3 | 0.7706 | 0.6079 |
| 23 | 318.0 | 0.7544 | 0.6428 |
| 24 | 332.9 | 0.7770 | 0.5997 |
| 25 | 346.6 | 0.7878 | 0.5776 |
| 26 | 360.3 | 0.7796 | 0.5901 |
| 27 | 374.0 | 0.7914 | 0.5622 |
| 28 | 387.7 | 0.7812 | 0.5803 |
| 29 | 401.7 | 0.7932 | 0.5491 |
| 30 | 416.6 | 0.7952 | 0.5489 |
| 31 | 431.6 | 0.7958 | 0.5424 |
| 32 | 445.9 | 0.7982 | 0.5343 |
| 33 | 460.5 | 0.8036 | 0.5220 |
| 34 | 474.2 | 0.7958 | 0.5367 |
| 35 | 488.0 | 0.8052 | 0.5199 |
| 36 | 501.6 | 0.7966 | 0.5416 |
| 37 | 515.0 | 0.8050 | 0.5168 |
| 38 | 528.4 | 0.8156 | 0.5079 |
| 39 | 541.9 | 0.8062 | 0.5134 |
| 40 | 555.5 | 0.8154 | 0.5058 |
| 41 | 570.2 | 0.8062 | 0.5108 |
| 42 | 584.8 | 0.8194 | 0.4831 |
| 43 | 599.1 | 0.8064 | 0.5158 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 43 | 0.60 | 0.00 | 2.96 | 0.59 | 4.16 | 9.62 |
| c1 | 43 | 1.19 | 0.00 | 2.84 | 1.18 | 5.25 | 8.49 |
| c2 | 43 | 2.91 | 0.01 | 2.64 | 2.89 | 8.46 | 5.29 |
| c3 | 43 | 5.80 | 0.00 | 2.05 | 5.77 | 13.63 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.04 | 118 | 78.29 |
| c1 | 1.0 | 1.00 | 114 | 79.24 |
| c2 | 1.0 | 0.93 | 105 | 79.71 |
| c3 | 1.0 | 0.72 | 82 | 78.57 |

Round time: {'median': 13.632, 'min': 13.147, 'max': 15.155}; aggregation: {'median': 0.0559, 'total': 2.707}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 176, 'accepted': 172, 'commits': 43, 'leaves': 4}
- traffic: sent 1171.1 MB, received 1144.5 MB
- peak memory (MB): clients {'c0': 384.1, 'c1': 337.4, 'c2': 333.3, 'c3': 327.1}, server 570.0

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
