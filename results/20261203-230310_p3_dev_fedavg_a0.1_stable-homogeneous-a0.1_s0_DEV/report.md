# Run 20261203-230310_p3_dev_fedavg_a0.1_stable-homogeneous-a0.1_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 42; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.218 | 94.59/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.211 | 46.82/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.197 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.24 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.6971 over a 600.0 s budget; final accuracy 0.8068
- time to target 0.7: 148.2 s
- accepted updates per client: {'0': 43, '1': 43, '2': 43, '3': 42}
- traffic: down 1144.5 MB (method extras 0.0), up 1137.9 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 109.58 ms = 1.34x (1.0x), c1 76.76 ms = 0.938x (1.0x), c2 86.84 ms = 1.062x (1.0x), c3 66.84 ms = 0.817x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.4 | 0.3934 | 1.8719 |
| 2 | 28.7 | 0.5296 | 1.3616 |
| 3 | 41.9 | 0.5426 | 1.1752 |
| 4 | 55.2 | 0.5922 | 1.0924 |
| 5 | 68.5 | 0.5664 | 1.0067 |
| 6 | 81.8 | 0.6006 | 1.0014 |
| 7 | 95.1 | 0.6094 | 0.9696 |
| 8 | 108.4 | 0.6454 | 0.9064 |
| 9 | 121.7 | 0.6794 | 0.8883 |
| 10 | 135.0 | 0.6398 | 0.8421 |
| 11 | 148.2 | 0.7056 | 0.8071 |
| 12 | 161.5 | 0.6476 | 0.8559 |
| 13 | 174.8 | 0.6978 | 0.7740 |
| 14 | 188.1 | 0.6626 | 0.7794 |
| 15 | 201.4 | 0.7114 | 0.7438 |
| 16 | 214.7 | 0.6862 | 0.7514 |
| 17 | 228.0 | 0.7254 | 0.7037 |
| 18 | 241.3 | 0.7178 | 0.7158 |
| 19 | 254.6 | 0.7512 | 0.6863 |
| 20 | 267.8 | 0.7266 | 0.6908 |
| 21 | 281.2 | 0.7388 | 0.6738 |
| 22 | 294.5 | 0.7478 | 0.6553 |
| 23 | 307.7 | 0.7402 | 0.6537 |
| 24 | 321.0 | 0.7400 | 0.6458 |
| 25 | 334.2 | 0.7574 | 0.6415 |
| 26 | 348.3 | 0.7462 | 0.6395 |
| 27 | 363.6 | 0.7662 | 0.6374 |
| 28 | 378.5 | 0.7464 | 0.6406 |
| 29 | 393.2 | 0.7484 | 0.6378 |
| 30 | 408.2 | 0.7632 | 0.6230 |
| 31 | 422.8 | 0.7648 | 0.6092 |
| 32 | 437.8 | 0.7520 | 0.6075 |
| 33 | 452.8 | 0.7806 | 0.6044 |
| 34 | 468.0 | 0.7630 | 0.6098 |
| 35 | 483.0 | 0.7800 | 0.5999 |
| 36 | 497.7 | 0.7922 | 0.5781 |
| 37 | 512.4 | 0.7872 | 0.5695 |
| 38 | 527.3 | 0.8060 | 0.5525 |
| 39 | 542.1 | 0.7954 | 0.5544 |
| 40 | 557.0 | 0.7868 | 0.5702 |
| 41 | 572.1 | 0.8012 | 0.5450 |
| 42 | 586.8 | 0.8068 | 0.5534 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 43 | 0.60 | 0.00 | 2.74 | 0.59 | 3.93 | 9.58 |
| c1 | 43 | 1.19 | 0.00 | 1.92 | 1.18 | 4.32 | 9.02 |
| c2 | 43 | 2.92 | 0.00 | 2.17 | 2.89 | 7.96 | 5.35 |
| c3 | 42 | 5.80 | 0.00 | 1.67 | 5.77 | 13.27 | 0.08 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.26 | 110 | 78.29 |
| c1 | 1.0 | 0.88 | 77 | 79.24 |
| c2 | 1.0 | 1.00 | 87 | 79.71 |
| c3 | 1.0 | 0.77 | 67 | 78.57 |

Round time: {'median': 13.272, 'min': 13.165, 'max': 15.243}; aggregation: {'median': 0.0734, 'total': 3.508}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 172, 'accepted': 171, 'commits': 42, 'leaves': 3}
- traffic: sent 1144.5 MB, received 1137.9 MB
- peak memory (MB): clients {'c0': 345.6, 'c1': 327.3, 'c2': 339.1, 'c3': 331.6}, server 532.6

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
