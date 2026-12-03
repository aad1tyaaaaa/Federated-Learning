# Run 20261203-214801_p3_tuning_fedavg_stable-homogeneous-a0.1_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 45; wall clock: 603.2 s
- git: ac00802392 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.156 | 94.63/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.251 | 46.82/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.253 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.264 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.6990 over a 600.0 s budget; final accuracy 0.8096
- time to target 0.7: 146.8 s
- accepted updates per client: {'0': 45, '1': 45, '2': 45, '3': 45}
- traffic: down 1217.7 MB (method extras 0.0), up 1197.8 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 99.12 ms = 1.233x (1.0x), c1 82.68 ms = 1.028x (1.0x), c2 78.1 ms = 0.972x (1.0x), c3 64.62 ms = 0.804x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 14.8 | 0.3934 | 1.8719 |
| 2 | 28.0 | 0.5296 | 1.3616 |
| 3 | 41.2 | 0.5426 | 1.1752 |
| 4 | 54.3 | 0.5922 | 1.0924 |
| 5 | 67.5 | 0.5664 | 1.0067 |
| 6 | 80.7 | 0.6006 | 1.0014 |
| 7 | 93.9 | 0.6094 | 0.9696 |
| 8 | 107.1 | 0.6454 | 0.9064 |
| 9 | 120.3 | 0.6794 | 0.8883 |
| 10 | 133.6 | 0.6398 | 0.8421 |
| 11 | 146.8 | 0.7056 | 0.8071 |
| 12 | 160.0 | 0.6476 | 0.8559 |
| 13 | 173.5 | 0.6978 | 0.7740 |
| 14 | 186.7 | 0.6626 | 0.7794 |
| 15 | 199.9 | 0.7114 | 0.7438 |
| 16 | 213.0 | 0.6862 | 0.7514 |
| 17 | 226.3 | 0.7254 | 0.7037 |
| 18 | 239.6 | 0.7178 | 0.7158 |
| 19 | 252.8 | 0.7512 | 0.6863 |
| 20 | 266.0 | 0.7266 | 0.6908 |
| 21 | 279.2 | 0.7388 | 0.6738 |
| 22 | 292.5 | 0.7478 | 0.6553 |
| 23 | 305.7 | 0.7402 | 0.6537 |
| 24 | 319.0 | 0.7400 | 0.6458 |
| 25 | 332.1 | 0.7574 | 0.6415 |
| 26 | 345.4 | 0.7462 | 0.6395 |
| 27 | 358.6 | 0.7662 | 0.6374 |
| 28 | 371.8 | 0.7464 | 0.6406 |
| 29 | 385.0 | 0.7484 | 0.6378 |
| 30 | 398.5 | 0.7632 | 0.6230 |
| 31 | 411.9 | 0.7648 | 0.6092 |
| 32 | 425.4 | 0.7520 | 0.6075 |
| 33 | 438.8 | 0.7806 | 0.6044 |
| 34 | 452.3 | 0.7630 | 0.6098 |
| 35 | 465.8 | 0.7800 | 0.5999 |
| 36 | 479.2 | 0.7922 | 0.5781 |
| 37 | 492.7 | 0.7872 | 0.5695 |
| 38 | 506.1 | 0.8060 | 0.5525 |
| 39 | 519.5 | 0.7954 | 0.5544 |
| 40 | 533.0 | 0.7868 | 0.5702 |
| 41 | 546.4 | 0.8012 | 0.5450 |
| 42 | 559.9 | 0.8068 | 0.5534 |
| 43 | 573.3 | 0.7818 | 0.5787 |
| 44 | 586.9 | 0.8068 | 0.5318 |
| 45 | 600.1 | 0.8096 | 0.5370 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.59 | 0.00 | 2.48 | 0.59 | 3.67 | 9.71 |
| c1 | 45 | 1.18 | 0.00 | 2.07 | 1.17 | 4.43 | 9.02 |
| c2 | 45 | 2.90 | 0.00 | 1.95 | 2.88 | 7.74 | 5.55 |
| c3 | 45 | 5.79 | 0.00 | 1.61 | 5.76 | 13.20 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.20 | 99 | 78.29 |
| c1 | 1.0 | 1.00 | 83 | 79.24 |
| c2 | 1.0 | 0.94 | 78 | 79.71 |
| c3 | 1.0 | 0.78 | 65 | 78.57 |

Round time: {'median': 13.207, 'min': 13.108, 'max': 14.744}; aggregation: {'median': 0.05, 'total': 2.283}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 184, 'accepted': 180, 'commits': 45, 'leaves': 3}
- traffic: sent 1217.7 MB, received 1197.8 MB
- peak memory (MB): clients {'c0': 346.2, 'c1': 324.1, 'c2': 342.6}, server 540.6

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
