# Run 20261203-221113_p3_tuning_fedprox_mu0.1_stable-homogeneous-a0.1_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 44; wall clock: 601.0 s
- git: ac00802392 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.185 | 94.74/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.247 | 46.84/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.242 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.217 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.6954 over a 600.0 s budget; final accuracy 0.8024
- time to target 0.7: 148.0 s
- accepted updates per client: {'0': 45, '1': 45, '2': 45, '3': 44}
- traffic: down 1197.8 MB (method extras 0.0), up 1197.8 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 98.86 ms = 1.24x (1.0x), c1 81.51 ms = 1.022x (1.0x), c2 77.98 ms = 0.978x (1.0x), c3 67.07 ms = 0.841x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.0 | 0.3936 | 1.8937 |
| 2 | 28.3 | 0.5150 | 1.3770 |
| 3 | 41.6 | 0.5398 | 1.1892 |
| 4 | 54.9 | 0.6186 | 1.1032 |
| 5 | 68.2 | 0.5680 | 1.0199 |
| 6 | 81.4 | 0.5862 | 1.0125 |
| 7 | 94.7 | 0.6092 | 0.9869 |
| 8 | 108.0 | 0.6272 | 0.9205 |
| 9 | 121.3 | 0.6762 | 0.9052 |
| 10 | 134.6 | 0.6344 | 0.8551 |
| 11 | 148.0 | 0.7028 | 0.8201 |
| 12 | 161.3 | 0.6472 | 0.8645 |
| 13 | 174.6 | 0.6986 | 0.7830 |
| 14 | 187.9 | 0.6608 | 0.7838 |
| 15 | 201.2 | 0.7104 | 0.7522 |
| 16 | 214.5 | 0.6852 | 0.7540 |
| 17 | 227.9 | 0.7252 | 0.7121 |
| 18 | 241.2 | 0.7140 | 0.7242 |
| 19 | 254.5 | 0.7498 | 0.6974 |
| 20 | 267.8 | 0.7222 | 0.6978 |
| 21 | 281.1 | 0.7338 | 0.6823 |
| 22 | 294.5 | 0.7454 | 0.6652 |
| 23 | 307.8 | 0.7394 | 0.6595 |
| 24 | 321.1 | 0.7316 | 0.6582 |
| 25 | 334.3 | 0.7554 | 0.6493 |
| 26 | 347.7 | 0.7420 | 0.6490 |
| 27 | 360.9 | 0.7606 | 0.6439 |
| 28 | 374.2 | 0.7438 | 0.6479 |
| 29 | 387.6 | 0.7516 | 0.6425 |
| 30 | 400.9 | 0.7562 | 0.6307 |
| 31 | 414.2 | 0.7600 | 0.6202 |
| 32 | 427.5 | 0.7486 | 0.6173 |
| 33 | 440.9 | 0.7766 | 0.6099 |
| 34 | 454.2 | 0.7580 | 0.6178 |
| 35 | 467.5 | 0.7790 | 0.6075 |
| 36 | 480.9 | 0.7848 | 0.5883 |
| 37 | 494.1 | 0.7834 | 0.5770 |
| 38 | 507.5 | 0.8006 | 0.5620 |
| 39 | 520.7 | 0.7910 | 0.5647 |
| 40 | 534.0 | 0.7856 | 0.5757 |
| 41 | 547.4 | 0.7978 | 0.5518 |
| 42 | 560.7 | 0.8046 | 0.5576 |
| 43 | 573.9 | 0.7820 | 0.5880 |
| 44 | 587.2 | 0.8024 | 0.5406 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.59 | 0.00 | 2.47 | 0.59 | 3.66 | 9.54 |
| c1 | 45 | 1.18 | 0.00 | 2.04 | 1.17 | 4.39 | 9.03 |
| c2 | 45 | 2.90 | 0.00 | 1.95 | 2.88 | 7.74 | 5.58 |
| c3 | 44 | 5.79 | 0.00 | 1.68 | 5.76 | 13.25 | 0.05 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.21 | 99 | 78.29 |
| c1 | 1.0 | 1.00 | 82 | 79.24 |
| c2 | 1.0 | 0.96 | 78 | 79.71 |
| c3 | 1.0 | 0.82 | 67 | 78.57 |

Round time: {'median': 13.258, 'min': 13.175, 'max': 14.952}; aggregation: {'median': 0.0466, 'total': 2.032}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 180, 'accepted': 179, 'commits': 44, 'leaves': 4, 'rejected_stopped': 1}
- traffic: sent 1197.8 MB, received 1197.8 MB
- peak memory (MB): clients {'c0': 389.2, 'c1': 352.4, 'c2': 356.4, 'c3': 353.6}, server 559.0

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
