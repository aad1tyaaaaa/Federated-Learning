# Run 20261203-212449_p3_tuning_fedprox_mu0.01_stable-homogeneous-a0.1_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 43; wall clock: 601.0 s
- git: ac00802392 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.184 | 94.68/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.177 | 46.81/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.182 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.201 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.6960 over a 600.0 s budget; final accuracy 0.7834
- time to target 0.7: 152.1 s
- accepted updates per client: {'0': 44, '1': 44, '2': 44, '3': 43}
- traffic: down 1171.1 MB (method extras 0.0), up 1164.5 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 118.76 ms = 1.29x (1.0x), c1 88.54 ms = 0.961x (1.0x), c2 95.64 ms = 1.039x (1.0x), c3 81.42 ms = 0.884x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 14.9 | 0.3914 | 1.8728 |
| 2 | 28.3 | 0.5336 | 1.3544 |
| 3 | 41.6 | 0.5432 | 1.1718 |
| 4 | 55.5 | 0.6112 | 1.0935 |
| 5 | 69.4 | 0.5612 | 1.0078 |
| 6 | 83.7 | 0.5986 | 1.0011 |
| 7 | 97.4 | 0.6092 | 0.9706 |
| 8 | 111.2 | 0.6420 | 0.9069 |
| 9 | 124.8 | 0.6802 | 0.8907 |
| 10 | 138.4 | 0.6386 | 0.8433 |
| 11 | 152.1 | 0.7056 | 0.8075 |
| 12 | 165.5 | 0.6498 | 0.8563 |
| 13 | 178.9 | 0.6970 | 0.7754 |
| 14 | 193.0 | 0.6614 | 0.7785 |
| 15 | 206.7 | 0.7102 | 0.7452 |
| 16 | 220.3 | 0.6848 | 0.7507 |
| 17 | 234.2 | 0.7260 | 0.7039 |
| 18 | 247.9 | 0.7168 | 0.7160 |
| 19 | 261.5 | 0.7518 | 0.6877 |
| 20 | 275.3 | 0.7274 | 0.6912 |
| 21 | 288.9 | 0.7354 | 0.6757 |
| 22 | 302.5 | 0.7494 | 0.6568 |
| 23 | 316.3 | 0.7420 | 0.6518 |
| 24 | 329.9 | 0.7364 | 0.6480 |
| 25 | 343.4 | 0.7554 | 0.6428 |
| 26 | 357.2 | 0.7444 | 0.6427 |
| 27 | 371.0 | 0.7658 | 0.6380 |
| 28 | 384.5 | 0.7482 | 0.6398 |
| 29 | 398.0 | 0.7540 | 0.6370 |
| 30 | 411.8 | 0.7634 | 0.6230 |
| 31 | 425.6 | 0.7656 | 0.6116 |
| 32 | 439.1 | 0.7514 | 0.6089 |
| 33 | 452.9 | 0.7824 | 0.6047 |
| 34 | 466.6 | 0.7622 | 0.6102 |
| 35 | 480.2 | 0.7812 | 0.5982 |
| 36 | 494.1 | 0.7896 | 0.5795 |
| 37 | 507.7 | 0.7842 | 0.5704 |
| 38 | 521.2 | 0.8038 | 0.5554 |
| 39 | 535.0 | 0.7944 | 0.5590 |
| 40 | 548.9 | 0.7902 | 0.5715 |
| 41 | 562.7 | 0.7978 | 0.5480 |
| 42 | 576.4 | 0.8062 | 0.5510 |
| 43 | 590.0 | 0.7834 | 0.5794 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 44 | 0.59 | 0.00 | 2.97 | 0.59 | 4.16 | 9.57 |
| c1 | 44 | 1.19 | 0.00 | 2.21 | 1.18 | 4.58 | 9.07 |
| c2 | 44 | 2.91 | 0.00 | 2.39 | 2.88 | 8.19 | 5.50 |
| c3 | 43 | 5.80 | 0.00 | 2.04 | 5.77 | 13.60 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.24 | 119 | 78.29 |
| c1 | 1.0 | 0.93 | 89 | 79.24 |
| c2 | 1.0 | 1.00 | 96 | 79.71 |
| c3 | 1.0 | 0.85 | 81 | 78.57 |

Round time: {'median': 13.606, 'min': 13.212, 'max': 14.88}; aggregation: {'median': 0.0575, 'total': 3.022}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 176, 'accepted': 175, 'commits': 43, 'leaves': 3}
- traffic: sent 1171.1 MB, received 1164.5 MB
- peak memory (MB): clients {'c0': 365.0, 'c1': 323.6, 'c2': 355.6, 'c3': 350.8}, server 544.1

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
