# Run 20261204-014133_p3_dev_fedprox_a100_stable-homogeneous-a100_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=100; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 43; wall clock: 601.0 s
- git: 40c0bd5515 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.213 | 94.4/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.131 | 46.82/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.237 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.236 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.7619 over a 600.0 s budget; final accuracy 0.8502
- time to target 0.7: 82.7 s
- accepted updates per client: {'0': 44, '1': 43, '2': 43, '3': 43}
- traffic: down 1171.1 MB (method extras 0.0), up 1157.9 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 117.94 ms = 1.198x (1.0x), c1 110.69 ms = 1.124x (1.0x), c2 86.23 ms = 0.876x (1.0x), c3 80.89 ms = 0.822x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.2 | 0.3632 | 1.9139 |
| 2 | 28.7 | 0.5934 | 1.1800 |
| 3 | 42.2 | 0.5872 | 1.0748 |
| 4 | 55.7 | 0.6782 | 0.8808 |
| 5 | 69.3 | 0.6826 | 0.8368 |
| 6 | 82.7 | 0.7224 | 0.7593 |
| 7 | 96.7 | 0.7280 | 0.7351 |
| 8 | 110.2 | 0.7468 | 0.7083 |
| 9 | 123.8 | 0.7536 | 0.6764 |
| 10 | 137.2 | 0.7492 | 0.6774 |
| 11 | 150.7 | 0.7516 | 0.6580 |
| 12 | 164.3 | 0.7688 | 0.6264 |
| 13 | 177.7 | 0.7704 | 0.6124 |
| 14 | 191.2 | 0.7752 | 0.6029 |
| 15 | 204.7 | 0.7778 | 0.6014 |
| 16 | 218.4 | 0.7732 | 0.6048 |
| 17 | 232.0 | 0.7816 | 0.5717 |
| 18 | 245.8 | 0.7892 | 0.5576 |
| 19 | 259.2 | 0.7914 | 0.5523 |
| 20 | 272.9 | 0.7994 | 0.5485 |
| 21 | 286.5 | 0.8088 | 0.5292 |
| 22 | 300.8 | 0.8110 | 0.5246 |
| 23 | 314.7 | 0.8178 | 0.5134 |
| 24 | 328.4 | 0.8064 | 0.5157 |
| 25 | 342.3 | 0.8202 | 0.5057 |
| 26 | 357.7 | 0.8220 | 0.4949 |
| 27 | 372.5 | 0.8136 | 0.4971 |
| 28 | 387.0 | 0.8124 | 0.5050 |
| 29 | 400.9 | 0.8202 | 0.4836 |
| 30 | 414.7 | 0.8212 | 0.4804 |
| 31 | 428.6 | 0.8324 | 0.4795 |
| 32 | 442.3 | 0.8380 | 0.4588 |
| 33 | 456.5 | 0.8334 | 0.4601 |
| 34 | 470.2 | 0.8358 | 0.4528 |
| 35 | 484.2 | 0.8372 | 0.4547 |
| 36 | 497.9 | 0.8350 | 0.4617 |
| 37 | 511.7 | 0.8272 | 0.4696 |
| 38 | 525.6 | 0.8322 | 0.4556 |
| 39 | 539.3 | 0.8456 | 0.4420 |
| 40 | 553.5 | 0.8480 | 0.4346 |
| 41 | 567.5 | 0.8430 | 0.4405 |
| 42 | 581.2 | 0.8418 | 0.4428 |
| 43 | 594.9 | 0.8502 | 0.4276 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 44 | 0.59 | 0.00 | 2.95 | 0.59 | 4.15 | 9.62 |
| c1 | 43 | 1.19 | 0.00 | 2.77 | 1.18 | 5.13 | 8.76 |
| c2 | 43 | 2.91 | 0.00 | 2.16 | 2.88 | 7.97 | 5.71 |
| c3 | 43 | 5.80 | 0.00 | 2.02 | 5.77 | 13.60 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.07 | 118 | 78.29 |
| c1 | 1.0 | 1.00 | 111 | 79.24 |
| c2 | 1.0 | 0.78 | 86 | 79.71 |
| c3 | 1.0 | 0.73 | 81 | 78.57 |

Round time: {'median': 13.607, 'min': 13.353, 'max': 15.285}; aggregation: {'median': 0.069, 'total': 3.54}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 176, 'accepted': 173, 'commits': 43, 'leaves': 4, 'rejected_stopped': 1}
- traffic: sent 1171.1 MB, received 1157.9 MB
- peak memory (MB): clients {'c0': 418.8, 'c1': 347.8, 'c2': 335.4, 'c3': 341.6}, server 564.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.935 cores, max 2.952; top Isolated Web Co 0.348, claude-desktop 0.215, firefox-bin 0.201, cinnamon 0.061, Xorg 0.05

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
