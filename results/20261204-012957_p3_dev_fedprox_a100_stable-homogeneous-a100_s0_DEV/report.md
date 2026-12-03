# Run 20261204-012957_p3_dev_fedprox_a100_stable-homogeneous-a100_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=100; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 42; wall clock: 601.0 s
- git: f82a015fb7 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.163 | 94.69/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.235 | 46.83/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.211 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.232 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.7617 over a 600.0 s budget; final accuracy 0.8418
- time to target 0.7: 83.3 s
- accepted updates per client: {'0': 43, '1': 43, '2': 43, '3': 42}
- traffic: down 1144.5 MB (method extras 0.0), up 1137.9 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 115.3 ms = 1.14x (1.0x), c1 99.85 ms = 0.987x (1.0x), c2 102.48 ms = 1.013x (1.0x), c3 81.85 ms = 0.809x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.0 | 0.3632 | 1.9139 |
| 2 | 28.4 | 0.5934 | 1.1800 |
| 3 | 42.1 | 0.5872 | 1.0748 |
| 4 | 55.8 | 0.6782 | 0.8808 |
| 5 | 69.5 | 0.6826 | 0.8368 |
| 6 | 83.3 | 0.7224 | 0.7593 |
| 7 | 96.9 | 0.7280 | 0.7351 |
| 8 | 110.4 | 0.7468 | 0.7083 |
| 9 | 124.3 | 0.7536 | 0.6764 |
| 10 | 137.9 | 0.7492 | 0.6774 |
| 11 | 151.6 | 0.7516 | 0.6580 |
| 12 | 165.4 | 0.7688 | 0.6264 |
| 13 | 179.0 | 0.7704 | 0.6124 |
| 14 | 192.7 | 0.7752 | 0.6029 |
| 15 | 206.5 | 0.7778 | 0.6014 |
| 16 | 220.3 | 0.7732 | 0.6048 |
| 17 | 234.0 | 0.7816 | 0.5717 |
| 18 | 247.8 | 0.7892 | 0.5576 |
| 19 | 261.5 | 0.7914 | 0.5523 |
| 20 | 275.3 | 0.7994 | 0.5485 |
| 21 | 289.0 | 0.8088 | 0.5292 |
| 22 | 302.7 | 0.8110 | 0.5246 |
| 23 | 316.3 | 0.8178 | 0.5134 |
| 24 | 330.0 | 0.8064 | 0.5157 |
| 25 | 343.7 | 0.8202 | 0.5057 |
| 26 | 357.5 | 0.8220 | 0.4949 |
| 27 | 371.2 | 0.8136 | 0.4971 |
| 28 | 384.9 | 0.8124 | 0.5050 |
| 29 | 398.6 | 0.8202 | 0.4836 |
| 30 | 412.2 | 0.8212 | 0.4804 |
| 31 | 426.6 | 0.8324 | 0.4795 |
| 32 | 447.6 | 0.8380 | 0.4588 |
| 33 | 465.4 | 0.8334 | 0.4601 |
| 34 | 480.4 | 0.8358 | 0.4528 |
| 35 | 495.6 | 0.8372 | 0.4547 |
| 36 | 509.8 | 0.8350 | 0.4617 |
| 37 | 523.3 | 0.8272 | 0.4696 |
| 38 | 537.5 | 0.8322 | 0.4556 |
| 39 | 551.0 | 0.8456 | 0.4420 |
| 40 | 564.3 | 0.8480 | 0.4346 |
| 41 | 577.7 | 0.8430 | 0.4405 |
| 42 | 591.1 | 0.8418 | 0.4428 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 43 | 0.60 | 0.00 | 2.88 | 0.59 | 4.08 | 9.77 |
| c1 | 43 | 1.19 | 0.00 | 2.50 | 1.18 | 4.87 | 8.89 |
| c2 | 43 | 2.91 | 0.01 | 2.56 | 2.89 | 8.38 | 5.33 |
| c3 | 42 | 5.80 | 0.00 | 2.05 | 5.77 | 13.64 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.13 | 115 | 78.29 |
| c1 | 1.0 | 0.97 | 100 | 79.24 |
| c2 | 1.0 | 1.00 | 102 | 79.71 |
| c3 | 1.0 | 0.80 | 82 | 78.57 |

Round time: {'median': 13.649, 'min': 13.259, 'max': 20.841}; aggregation: {'median': 0.0635, 'total': 3.021}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 172, 'accepted': 171, 'commits': 42, 'leaves': 3}
- traffic: sent 1144.5 MB, received 1137.9 MB
- peak memory (MB): clients {'c0': 336.9, 'c1': 348.1, 'c2': 350.2, 'c3': 338.6}, server 523.4
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 1.17 cores, max 6.137; top claude-desktop 0.331, Isolated Web Co 0.276, firefox-bin 0.263, cinnamon 0.107, Xorg 0.067

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
