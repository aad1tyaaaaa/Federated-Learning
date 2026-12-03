# Run 20261204-031456_p4_tuning_fedbuff_eta0.5_stable-severe-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 162; wall clock: 603.8 s
- git: baa6ab7002 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.215 | 94.72/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.23 | 46.82/46.83 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.239 | 18.26/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.234 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.7048 over a 600.0 s budget; final accuracy 0.7836
- time to target 0.7: 150.1 s
- accepted updates per client: {'0': 178, '1': 91, '2': 38, '3': 18}
- traffic: down 2189.2 MB (method extras 0.0), up 2162.6 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.48, p50 1, p95 8, max 12; per client: c0 mean 0.36 / p95 1 / max 2 (n=178), c1 mean 1.33 / p95 2 / max 2 (n=91), c2 mean 3.711 / p95 5 / max 5 (n=38), c3 mean 8.611 / p95 12 / max 12 (n=18)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 77.16 ms = 1.0x (1.0x), c1 165.44 ms = 2.144x (2.0x), c2 375.66 ms = 4.869x (4.0x), c3 811.43 ms = 10.516x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 8.7 | 0.2372 | 2.1982 |
| 3 | 17.7 | 0.2808 | 1.9289 |
| 5 | 26.0 | 0.3640 | 1.7714 |
| 7 | 32.6 | 0.3740 | 1.5840 |
| 9 | 42.4 | 0.4048 | 1.3441 |
| 12 | 52.4 | 0.4942 | 1.2378 |
| 14 | 57.6 | 0.5446 | 1.1585 |
| 16 | 67.0 | 0.5848 | 1.1294 |
| 18 | 74.3 | 0.6098 | 1.0274 |
| 20 | 83.8 | 0.6362 | 0.9871 |
| 23 | 92.5 | 0.6436 | 0.9354 |
| 24 | 97.7 | 0.6612 | 0.8822 |
| 26 | 104.5 | 0.6648 | 0.8715 |
| 28 | 112.8 | 0.6638 | 0.8968 |
| 30 | 118.9 | 0.6724 | 0.8275 |
| 32 | 126.5 | 0.6766 | 0.8750 |
| 34 | 135.0 | 0.6800 | 0.8478 |
| 36 | 142.2 | 0.6794 | 0.8667 |
| 39 | 150.1 | 0.7250 | 0.7404 |
| 41 | 159.5 | 0.7074 | 0.8095 |
| 43 | 166.7 | 0.7182 | 0.8107 |
| 45 | 174.8 | 0.7036 | 0.7870 |
| 48 | 183.4 | 0.7332 | 0.7686 |
| 50 | 192.7 | 0.7218 | 0.8195 |
| 52 | 199.9 | 0.7098 | 0.8215 |
| 54 | 207.6 | 0.7406 | 0.7001 |
| 57 | 216.3 | 0.7426 | 0.7302 |
| 59 | 225.6 | 0.7226 | 0.8100 |
| 62 | 235.0 | 0.7422 | 0.7100 |
| 65 | 244.4 | 0.7490 | 0.6811 |
| 67 | 254.1 | 0.7620 | 0.6342 |
| 70 | 264.0 | 0.7538 | 0.7086 |
| 72 | 271.2 | 0.7582 | 0.6752 |
| 74 | 278.4 | 0.7594 | 0.6803 |
| 77 | 287.7 | 0.7622 | 0.6702 |
| 79 | 296.9 | 0.7492 | 0.7317 |
| 82 | 306.4 | 0.7602 | 0.6704 |
| 84 | 312.7 | 0.7658 | 0.6739 |
| 86 | 319.1 | 0.7656 | 0.6402 |
| 88 | 328.5 | 0.7732 | 0.6391 |
| 90 | 335.8 | 0.7684 | 0.6436 |
| 93 | 345.3 | 0.7684 | 0.6452 |
| 95 | 351.9 | 0.7638 | 0.6559 |
| 97 | 361.1 | 0.7574 | 0.7045 |
| 100 | 371.1 | 0.7784 | 0.6000 |
| 103 | 380.6 | 0.7832 | 0.5802 |
| 105 | 389.1 | 0.7806 | 0.5974 |
| 108 | 398.4 | 0.7822 | 0.5869 |
| 110 | 405.7 | 0.7810 | 0.6153 |
| 112 | 412.8 | 0.7810 | 0.6097 |
| 114 | 422.1 | 0.7620 | 0.6911 |
| 117 | 431.5 | 0.7854 | 0.5920 |
| 119 | 438.8 | 0.7890 | 0.5896 |
| 121 | 445.9 | 0.7816 | 0.5926 |
| 122 | 450.2 | 0.7814 | 0.5970 |
| 124 | 457.0 | 0.7780 | 0.5827 |
| 126 | 465.4 | 0.7758 | 0.6033 |
| 129 | 474.8 | 0.7688 | 0.6303 |
| 131 | 482.7 | 0.7860 | 0.5677 |
| 133 | 489.5 | 0.7928 | 0.5550 |
| 135 | 496.4 | 0.7850 | 0.5733 |
| 137 | 503.3 | 0.7900 | 0.5640 |
| 138 | 508.8 | 0.7998 | 0.5381 |
| 140 | 515.1 | 0.8022 | 0.5392 |
| 142 | 525.0 | 0.7914 | 0.5615 |
| 145 | 534.5 | 0.7926 | 0.5483 |
| 147 | 542.4 | 0.7920 | 0.5797 |
| 149 | 549.6 | 0.7946 | 0.5619 |
| 151 | 558.3 | 0.7942 | 0.5542 |
| 154 | 567.1 | 0.7952 | 0.5534 |
| 156 | 574.3 | 0.8034 | 0.5216 |
| 157 | 579.5 | 0.8074 | 0.5252 |
| 159 | 586.4 | 0.8072 | 0.5241 |
| 161 | 593.1 | 0.8030 | 0.5141 |
| 162 | 599.2 | 0.7836 | 0.5942 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 178 | 0.57 | 0.00 | 1.93 | 0.57 | 3.09 | 0.04 |
| c1 | 91 | 1.17 | 0.00 | 4.14 | 1.18 | 6.53 | 0.04 |
| c2 | 38 | 2.89 | 0.00 | 9.39 | 2.89 | 15.21 | 0.04 |
| c3 | 18 | 5.77 | 0.00 | 20.29 | 5.85 | 31.88 | 0.03 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 77 | 72.85 |
| c1 | 2.0 | 2.14 | 165 | 140.84 |
| c2 | 4.0 | 4.87 | 376 | 293.94 |
| c3 | 8.0 | 10.52 | 811 | 579.97 |

Round time: None; aggregation: {'median': 0.0231, 'total': 3.891}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 329, 'accepted': 325, 'commits': 162, 'eval_skipped': 161, 'leaves': 4}
- traffic: sent 2189.2 MB, received 2162.6 MB
- peak memory (MB): clients {'c0': 326.7, 'c1': 323.0, 'c2': 317.1, 'c3': 316.0}, server 581.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.425 cores, max 1.051; top claude-desktop 0.228, cinnamon 0.075, Xorg 0.065, claude 0.021, mintreport-tray 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
