# Run 20261203-231450_p3_dev_fedprox_a0.5_stable-homogeneous-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 38; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.222 | 94.67/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.278 | 46.82/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.282 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.236 | 8.77/9.08 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.7086 over a 600.0 s budget; final accuracy 0.8148
- time to target 0.7: 142.2 s
- accepted updates per client: {'0': 39, '1': 39, '2': 39, '3': 38}
- traffic: down 1038.1 MB (method extras 0.0), up 1031.4 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 174.05 ms = 0.989x (1.0x), c1 185.66 ms = 1.055x (1.0x), c2 177.88 ms = 1.011x (1.0x), c3 142.52 ms = 0.81x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 20.0 | 0.3230 | 1.9632 |
| 2 | 35.4 | 0.4378 | 1.5165 |
| 3 | 50.4 | 0.4716 | 1.2633 |
| 4 | 65.7 | 0.6276 | 1.0611 |
| 5 | 80.8 | 0.6500 | 0.9985 |
| 6 | 96.2 | 0.6402 | 0.9402 |
| 7 | 111.7 | 0.6736 | 0.8710 |
| 8 | 127.0 | 0.6858 | 0.8259 |
| 9 | 142.2 | 0.7162 | 0.7736 |
| 10 | 157.5 | 0.7048 | 0.7870 |
| 11 | 172.7 | 0.7246 | 0.7222 |
| 12 | 188.2 | 0.7412 | 0.7077 |
| 13 | 203.4 | 0.7296 | 0.7109 |
| 14 | 218.8 | 0.7472 | 0.6946 |
| 15 | 233.9 | 0.7464 | 0.6845 |
| 16 | 249.5 | 0.7492 | 0.6797 |
| 17 | 265.0 | 0.7502 | 0.6697 |
| 18 | 280.4 | 0.7654 | 0.6356 |
| 19 | 295.6 | 0.7646 | 0.6329 |
| 20 | 310.8 | 0.7740 | 0.6193 |
| 21 | 326.2 | 0.7816 | 0.5974 |
| 22 | 341.4 | 0.7714 | 0.6058 |
| 23 | 356.8 | 0.7548 | 0.6427 |
| 24 | 372.7 | 0.7768 | 0.5989 |
| 25 | 387.8 | 0.7872 | 0.5769 |
| 26 | 403.2 | 0.7792 | 0.5904 |
| 27 | 418.5 | 0.7920 | 0.5637 |
| 28 | 433.9 | 0.7808 | 0.5800 |
| 29 | 449.2 | 0.7920 | 0.5492 |
| 30 | 464.8 | 0.7944 | 0.5493 |
| 31 | 480.0 | 0.7968 | 0.5405 |
| 32 | 495.6 | 0.7990 | 0.5344 |
| 33 | 511.0 | 0.8038 | 0.5215 |
| 34 | 526.5 | 0.7966 | 0.5374 |
| 35 | 541.8 | 0.8032 | 0.5199 |
| 36 | 557.1 | 0.7958 | 0.5415 |
| 37 | 572.4 | 0.8036 | 0.5174 |
| 38 | 587.7 | 0.8148 | 0.5086 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 39 | 0.61 | 0.01 | 4.35 | 0.61 | 5.61 | 9.77 |
| c1 | 39 | 1.21 | 0.01 | 4.64 | 1.19 | 7.05 | 8.29 |
| c2 | 39 | 2.94 | 0.01 | 4.45 | 2.89 | 10.29 | 5.04 |
| c3 | 38 | 5.82 | 0.01 | 3.56 | 5.78 | 15.20 | 0.13 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.98 | 174 | 78.29 |
| c1 | 1.0 | 1.04 | 186 | 79.24 |
| c2 | 1.0 | 1.00 | 178 | 79.71 |
| c3 | 1.0 | 0.80 | 143 | 78.57 |

Round time: {'median': 15.213, 'min': 14.869, 'max': 19.907}; aggregation: {'median': 0.1112, 'total': 4.861}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 156, 'accepted': 155, 'commits': 38, 'leaves': 3}
- traffic: sent 1038.1 MB, received 1031.4 MB
- peak memory (MB): clients {'c0': 349.9, 'c1': 341.9, 'c2': 342.6, 'c3': 336.5}, server 526.5

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
