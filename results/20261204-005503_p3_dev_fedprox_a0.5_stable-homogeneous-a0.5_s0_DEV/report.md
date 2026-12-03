# Run 20261204-005503_p3_dev_fedprox_a0.5_stable-homogeneous-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 44; wall clock: 602.5 s
- git: f82a015fb7 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.182 | 94.71/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.218 | 46.83/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.216 | 18.26/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.223 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.7226 over a 600.0 s budget; final accuracy 0.8084
- time to target 0.7: 124.0 s
- accepted updates per client: {'0': 44, '1': 44, '2': 44, '3': 44}
- traffic: down 1197.8 MB (method extras 0.0), up 1171.2 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 101.31 ms = 1.067x (1.0x), c1 95.33 ms = 1.004x (1.0x), c2 94.59 ms = 0.996x (1.0x), c3 74.42 ms = 0.784x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.5 | 0.3230 | 1.9632 |
| 2 | 29.1 | 0.4378 | 1.5165 |
| 3 | 42.8 | 0.4716 | 1.2633 |
| 4 | 56.4 | 0.6276 | 1.0611 |
| 5 | 69.9 | 0.6500 | 0.9985 |
| 6 | 83.4 | 0.6402 | 0.9402 |
| 7 | 96.9 | 0.6736 | 0.8710 |
| 8 | 110.4 | 0.6858 | 0.8259 |
| 9 | 124.0 | 0.7162 | 0.7736 |
| 10 | 137.5 | 0.7048 | 0.7870 |
| 11 | 151.1 | 0.7246 | 0.7222 |
| 12 | 164.7 | 0.7412 | 0.7077 |
| 13 | 178.2 | 0.7296 | 0.7109 |
| 14 | 191.7 | 0.7472 | 0.6946 |
| 15 | 205.2 | 0.7464 | 0.6845 |
| 16 | 218.7 | 0.7492 | 0.6797 |
| 17 | 232.3 | 0.7502 | 0.6697 |
| 18 | 245.9 | 0.7654 | 0.6356 |
| 19 | 259.4 | 0.7646 | 0.6329 |
| 20 | 273.0 | 0.7740 | 0.6193 |
| 21 | 286.6 | 0.7816 | 0.5974 |
| 22 | 300.1 | 0.7714 | 0.6058 |
| 23 | 313.7 | 0.7548 | 0.6427 |
| 24 | 327.2 | 0.7768 | 0.5989 |
| 25 | 340.6 | 0.7872 | 0.5769 |
| 26 | 354.1 | 0.7792 | 0.5904 |
| 27 | 367.6 | 0.7920 | 0.5637 |
| 28 | 381.1 | 0.7808 | 0.5800 |
| 29 | 394.7 | 0.7920 | 0.5492 |
| 30 | 408.3 | 0.7944 | 0.5493 |
| 31 | 421.8 | 0.7968 | 0.5405 |
| 32 | 435.3 | 0.7990 | 0.5344 |
| 33 | 448.7 | 0.8038 | 0.5215 |
| 34 | 462.3 | 0.7966 | 0.5374 |
| 35 | 475.8 | 0.8032 | 0.5199 |
| 36 | 489.3 | 0.7958 | 0.5415 |
| 37 | 502.8 | 0.8036 | 0.5174 |
| 38 | 516.4 | 0.8148 | 0.5086 |
| 39 | 529.9 | 0.8066 | 0.5134 |
| 40 | 543.4 | 0.8164 | 0.5048 |
| 41 | 557.0 | 0.8060 | 0.5100 |
| 42 | 570.5 | 0.8176 | 0.4834 |
| 43 | 584.1 | 0.8074 | 0.5169 |
| 44 | 597.6 | 0.8084 | 0.5075 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 44 | 0.60 | 0.00 | 2.53 | 0.59 | 3.73 | 9.78 |
| c1 | 44 | 1.19 | 0.00 | 2.38 | 1.18 | 4.76 | 8.78 |
| c2 | 44 | 2.91 | 0.01 | 2.37 | 2.89 | 8.17 | 5.35 |
| c3 | 44 | 5.80 | 0.00 | 1.86 | 5.77 | 13.46 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.06 | 101 | 78.29 |
| c1 | 1.0 | 1.00 | 95 | 79.24 |
| c2 | 1.0 | 0.99 | 95 | 79.71 |
| c3 | 1.0 | 0.78 | 74 | 78.57 |

Round time: {'median': 13.474, 'min': 13.353, 'max': 15.467}; aggregation: {'median': 0.0616, 'total': 2.741}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 180, 'accepted': 176, 'commits': 44, 'leaves': 3}
- traffic: sent 1197.8 MB, received 1171.2 MB
- peak memory (MB): clients {'c0': 390.8, 'c1': 371.9, 'c2': 347.8, 'c3': 336.0}, server 580.5
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.478 cores, max 1.05; top claude-desktop 0.224, cinnamon 0.084, Xorg 0.072, Isolated Web Co 0.034, mintreport-tray 0.014

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
