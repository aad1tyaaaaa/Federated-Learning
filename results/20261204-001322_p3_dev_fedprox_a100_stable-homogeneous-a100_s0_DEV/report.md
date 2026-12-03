# Run 20261204-001322_p3_dev_fedprox_a100_stable-homogeneous-a100_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=100; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 41; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.263 | 94.68/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.26 | 46.82/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.264 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.31 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.7524 over a 600.0 s budget; final accuracy 0.8430
- time to target 0.7: 94.2 s
- accepted updates per client: {'0': 42, '1': 42, '2': 42, '3': 41}
- traffic: down 1117.9 MB (method extras 0.0), up 1111.3 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 150.4 ms = 1.047x (1.0x), c1 147.77 ms = 1.029x (1.0x), c2 139.52 ms = 0.971x (1.0x), c3 113.3 ms = 0.789x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 18.9 | 0.3632 | 1.9139 |
| 2 | 34.3 | 0.5934 | 1.1800 |
| 3 | 49.5 | 0.5872 | 1.0748 |
| 4 | 65.3 | 0.6782 | 0.8808 |
| 5 | 80.3 | 0.6826 | 0.8368 |
| 6 | 94.2 | 0.7224 | 0.7593 |
| 7 | 108.8 | 0.7280 | 0.7351 |
| 8 | 123.6 | 0.7468 | 0.7083 |
| 9 | 138.5 | 0.7536 | 0.6764 |
| 10 | 153.3 | 0.7492 | 0.6774 |
| 11 | 168.6 | 0.7516 | 0.6580 |
| 12 | 182.3 | 0.7688 | 0.6264 |
| 13 | 196.0 | 0.7704 | 0.6124 |
| 14 | 210.5 | 0.7752 | 0.6029 |
| 15 | 224.1 | 0.7778 | 0.6014 |
| 16 | 237.6 | 0.7732 | 0.6048 |
| 17 | 251.0 | 0.7816 | 0.5717 |
| 18 | 264.5 | 0.7892 | 0.5576 |
| 19 | 278.9 | 0.7914 | 0.5523 |
| 20 | 293.6 | 0.7994 | 0.5485 |
| 21 | 308.3 | 0.8088 | 0.5292 |
| 22 | 322.9 | 0.8110 | 0.5246 |
| 23 | 337.8 | 0.8178 | 0.5134 |
| 24 | 352.4 | 0.8064 | 0.5157 |
| 25 | 367.5 | 0.8202 | 0.5057 |
| 26 | 381.0 | 0.8220 | 0.4949 |
| 27 | 395.5 | 0.8136 | 0.4971 |
| 28 | 410.6 | 0.8124 | 0.5050 |
| 29 | 425.1 | 0.8202 | 0.4836 |
| 30 | 439.6 | 0.8212 | 0.4804 |
| 31 | 453.8 | 0.8324 | 0.4795 |
| 32 | 468.7 | 0.8380 | 0.4588 |
| 33 | 482.2 | 0.8334 | 0.4601 |
| 34 | 495.5 | 0.8358 | 0.4528 |
| 35 | 509.0 | 0.8372 | 0.4547 |
| 36 | 522.3 | 0.8350 | 0.4617 |
| 37 | 535.7 | 0.8272 | 0.4696 |
| 38 | 549.0 | 0.8322 | 0.4556 |
| 39 | 563.2 | 0.8456 | 0.4420 |
| 40 | 577.2 | 0.8480 | 0.4346 |
| 41 | 591.0 | 0.8430 | 0.4405 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 42 | 0.60 | 0.00 | 3.76 | 0.60 | 4.96 | 9.23 |
| c1 | 42 | 1.20 | 0.01 | 3.69 | 1.18 | 6.09 | 8.36 |
| c2 | 42 | 2.92 | 0.01 | 3.49 | 2.89 | 9.31 | 5.20 |
| c3 | 41 | 5.81 | 0.00 | 2.83 | 5.77 | 14.43 | 0.09 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.02 | 150 | 78.29 |
| c1 | 1.0 | 1.00 | 148 | 79.24 |
| c2 | 1.0 | 0.94 | 140 | 79.71 |
| c3 | 1.0 | 0.77 | 113 | 78.57 |

Round time: {'median': 14.436, 'min': 13.242, 'max': 18.776}; aggregation: {'median': 0.075, 'total': 3.158}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 168, 'accepted': 167, 'commits': 41, 'leaves': 3}
- traffic: sent 1117.9 MB, received 1111.3 MB
- peak memory (MB): clients {'c0': 379.0, 'c1': 346.1, 'c2': 336.4, 'c3': 332.3}, server 532.9

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
