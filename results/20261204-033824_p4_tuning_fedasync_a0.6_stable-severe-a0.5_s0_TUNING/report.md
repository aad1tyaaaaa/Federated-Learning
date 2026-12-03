# Run 20261204-033824_p4_tuning_fedasync_a0.6_stable-severe-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 306; wall clock: 603.7 s
- git: baa6ab7002 dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.216 | 94.49/94.7 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.212 | 46.83/46.82 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.226 | 18.26/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.214 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedasync; accuracy-time area 0.7026 over a 600.0 s budget; final accuracy 0.7954
- time to target 0.7: 157.1 s
- accepted updates per client: {'0': 169, '1': 83, '2': 36, '3': 18}
- traffic: down 2062.8 MB (method extras 0.0), up 2042.8 MB (extras 0.0)
- staleness of accepted updates (versions): mean 2.977, p50 2, p95 15, max 21; per client: c0 mean 0.805 / p95 2 / max 3 (n=169), c1 mean 2.663 / p95 4 / max 4 (n=83), c2 mean 7.5 / p95 9 / max 10 (n=36), c3 mean 15.778 / p95 21 / max 21 (n=18)
- rejected updates by reason: {'stopped': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 86.18 ms = 1.0x (1.0x), c1 191.31 ms = 2.22x (2.0x), c2 427.81 ms = 4.964x (4.0x), c3 806.12 ms = 9.354x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 2 | 9.8 | 0.2676 | 2.2055 |
| 6 | 17.9 | 0.4014 | 1.6079 |
| 11 | 27.9 | 0.4340 | 1.5701 |
| 15 | 37.1 | 0.4456 | 1.6203 |
| 20 | 46.7 | 0.5996 | 1.0623 |
| 25 | 55.4 | 0.5078 | 1.2352 |
| 29 | 62.8 | 0.5232 | 1.1992 |
| 33 | 72.8 | 0.5346 | 1.1852 |
| 38 | 80.7 | 0.6134 | 1.0895 |
| 43 | 90.5 | 0.6594 | 0.9082 |
| 48 | 100.1 | 0.6440 | 0.9807 |
| 52 | 109.9 | 0.6974 | 0.9625 |
| 58 | 119.4 | 0.6818 | 0.8307 |
| 63 | 128.8 | 0.6946 | 0.8717 |
| 67 | 137.5 | 0.6380 | 1.0576 |
| 72 | 147.4 | 0.6754 | 0.9249 |
| 78 | 157.1 | 0.7042 | 0.8420 |
| 83 | 166.9 | 0.6942 | 0.9468 |
| 87 | 176.8 | 0.7302 | 0.7285 |
| 93 | 185.0 | 0.7260 | 0.8166 |
| 96 | 192.5 | 0.7264 | 0.8071 |
| 100 | 200.0 | 0.7342 | 0.7524 |
| 104 | 209.3 | 0.7482 | 0.7332 |
| 109 | 218.5 | 0.6770 | 0.9495 |
| 114 | 227.9 | 0.7366 | 0.7142 |
| 118 | 237.0 | 0.7196 | 0.8175 |
| 123 | 244.5 | 0.7528 | 0.7096 |
| 127 | 254.3 | 0.7492 | 0.7332 |
| 132 | 261.8 | 0.7514 | 0.6709 |
| 136 | 271.8 | 0.7452 | 0.7908 |
| 142 | 281.6 | 0.7440 | 0.7777 |
| 146 | 289.3 | 0.7706 | 0.6401 |
| 151 | 299.2 | 0.7242 | 0.8611 |
| 156 | 309.0 | 0.7558 | 0.7525 |
| 162 | 318.9 | 0.7658 | 0.6909 |
| 167 | 328.5 | 0.7442 | 0.7427 |
| 172 | 338.2 | 0.7800 | 0.5961 |
| 177 | 345.9 | 0.7722 | 0.6364 |
| 180 | 353.5 | 0.7808 | 0.6394 |
| 184 | 361.1 | 0.7580 | 0.6728 |
| 188 | 368.8 | 0.7798 | 0.6350 |
| 192 | 376.3 | 0.7656 | 0.6531 |
| 195 | 383.9 | 0.7712 | 0.6490 |
| 200 | 393.7 | 0.7594 | 0.6676 |
| 206 | 403.5 | 0.7896 | 0.5850 |
| 211 | 413.2 | 0.7460 | 0.7275 |
| 215 | 422.9 | 0.7396 | 0.7983 |
| 221 | 432.6 | 0.7856 | 0.6073 |
| 226 | 441.3 | 0.7608 | 0.6910 |
| 229 | 448.9 | 0.7504 | 0.7384 |
| 234 | 458.7 | 0.7922 | 0.5537 |
| 239 | 467.0 | 0.7868 | 0.6052 |
| 243 | 474.5 | 0.7804 | 0.5983 |
| 246 | 482.1 | 0.7724 | 0.6237 |
| 250 | 489.6 | 0.7728 | 0.6159 |
| 254 | 497.2 | 0.7880 | 0.5969 |
| 258 | 504.7 | 0.7766 | 0.5990 |
| 261 | 511.8 | 0.7812 | 0.6015 |
| 265 | 520.3 | 0.7816 | 0.5878 |
| 271 | 530.2 | 0.7986 | 0.5387 |
| 276 | 539.6 | 0.7892 | 0.5760 |
| 279 | 547.0 | 0.7806 | 0.6048 |
| 284 | 557.0 | 0.7674 | 0.6685 |
| 289 | 566.6 | 0.8048 | 0.5254 |
| 294 | 575.3 | 0.7952 | 0.5667 |
| 298 | 582.9 | 0.8004 | 0.5329 |
| 303 | 592.8 | 0.7728 | 0.6863 |
| 306 | 599.0 | 0.7954 | 0.5636 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 169 | 0.57 | 0.00 | 2.15 | 0.57 | 3.32 | 0.03 |
| c1 | 83 | 1.17 | 0.00 | 4.78 | 1.18 | 7.14 | 0.03 |
| c2 | 36 | 2.89 | 0.00 | 10.70 | 2.89 | 16.51 | 0.03 |
| c3 | 18 | 5.77 | 0.01 | 20.15 | 5.85 | 31.87 | 0.03 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 86 | 72.85 |
| c1 | 2.0 | 2.22 | 191 | 140.84 |
| c2 | 4.0 | 4.97 | 428 | 293.94 |
| c3 | 8.0 | 9.36 | 806 | 579.97 |

Round time: None; aggregation: {'median': 0.0254, 'total': 8.07}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 310, 'accepted': 306, 'commits': 306, 'eval_skipped': 304, 'leaves': 4, 'rejected_stopped': 1}
- traffic: sent 2062.8 MB, received 2042.8 MB
- peak memory (MB): clients {'c0': 327.6, 'c1': 331.7, 'c2': 327.7, 'c3': 323.3}, server 545.7
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.395 cores, max 0.812; top claude-desktop 0.2, cinnamon 0.075, Xorg 0.065, claude 0.019, mintreport-tray 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
