# Run 20261203-225134_p3_dev_fedavg_a100_stable-homogeneous-a100_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=100; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 45; wall clock: 601.7 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.204 | 94.44/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.233 | 46.82/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.131 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.26 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.7638 over a 600.0 s budget; final accuracy 0.8412
- time to target 0.7: 81.3 s
- accepted updates per client: {'0': 45, '1': 45, '2': 45, '3': 45}
- traffic: down 1217.7 MB (method extras 0.0), up 1197.8 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 103.62 ms = 1.442x (1.0x), c1 65.34 ms = 0.91x (1.0x), c2 78.34 ms = 1.09x (1.0x), c3 64.25 ms = 0.894x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 14.9 | 0.3632 | 1.9139 |
| 2 | 28.1 | 0.5866 | 1.1808 |
| 3 | 41.5 | 0.5844 | 1.0764 |
| 4 | 54.7 | 0.6784 | 0.8803 |
| 5 | 67.9 | 0.6838 | 0.8359 |
| 6 | 81.3 | 0.7216 | 0.7589 |
| 7 | 94.5 | 0.7278 | 0.7349 |
| 8 | 107.7 | 0.7470 | 0.7076 |
| 9 | 120.9 | 0.7536 | 0.6759 |
| 10 | 134.2 | 0.7480 | 0.6783 |
| 11 | 147.6 | 0.7514 | 0.6578 |
| 12 | 160.9 | 0.7696 | 0.6262 |
| 13 | 174.1 | 0.7706 | 0.6131 |
| 14 | 187.4 | 0.7752 | 0.6029 |
| 15 | 200.7 | 0.7776 | 0.6004 |
| 16 | 213.9 | 0.7754 | 0.6024 |
| 17 | 227.2 | 0.7814 | 0.5714 |
| 18 | 240.5 | 0.7888 | 0.5581 |
| 19 | 253.8 | 0.7912 | 0.5526 |
| 20 | 267.1 | 0.7998 | 0.5482 |
| 21 | 280.3 | 0.8096 | 0.5289 |
| 22 | 293.6 | 0.8094 | 0.5252 |
| 23 | 306.9 | 0.8178 | 0.5138 |
| 24 | 320.1 | 0.8068 | 0.5158 |
| 25 | 333.4 | 0.8198 | 0.5054 |
| 26 | 346.6 | 0.8230 | 0.4944 |
| 27 | 359.8 | 0.8136 | 0.4970 |
| 28 | 373.2 | 0.8114 | 0.5058 |
| 29 | 386.4 | 0.8196 | 0.4839 |
| 30 | 399.6 | 0.8210 | 0.4802 |
| 31 | 412.8 | 0.8332 | 0.4795 |
| 32 | 426.1 | 0.8382 | 0.4591 |
| 33 | 439.4 | 0.8324 | 0.4605 |
| 34 | 452.6 | 0.8354 | 0.4536 |
| 35 | 465.9 | 0.8392 | 0.4542 |
| 36 | 479.1 | 0.8350 | 0.4613 |
| 37 | 492.3 | 0.8260 | 0.4694 |
| 38 | 505.6 | 0.8306 | 0.4565 |
| 39 | 518.8 | 0.8468 | 0.4416 |
| 40 | 532.1 | 0.8476 | 0.4353 |
| 41 | 545.3 | 0.8424 | 0.4411 |
| 42 | 558.6 | 0.8416 | 0.4432 |
| 43 | 571.8 | 0.8508 | 0.4267 |
| 44 | 585.1 | 0.8446 | 0.4369 |
| 45 | 598.3 | 0.8412 | 0.4346 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.59 | 0.00 | 2.59 | 0.59 | 3.78 | 9.50 |
| c1 | 45 | 1.18 | 0.00 | 1.63 | 1.17 | 3.99 | 9.24 |
| c2 | 45 | 2.90 | 0.00 | 1.96 | 2.88 | 7.75 | 5.51 |
| c3 | 45 | 5.79 | 0.00 | 1.61 | 5.76 | 13.18 | 0.05 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.32 | 104 | 78.29 |
| c1 | 1.0 | 0.83 | 65 | 79.24 |
| c2 | 1.0 | 1.00 | 78 | 79.71 |
| c3 | 1.0 | 0.82 | 64 | 78.57 |

Round time: {'median': 13.184, 'min': 13.132, 'max': 14.819}; aggregation: {'median': 0.042, 'total': 2.744}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 184, 'accepted': 180, 'commits': 45, 'leaves': 3}
- traffic: sent 1217.7 MB, received 1197.8 MB
- peak memory (MB): clients {'c0': 326.8, 'c1': 323.5, 'c2': 324.3}, server 537.3

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
