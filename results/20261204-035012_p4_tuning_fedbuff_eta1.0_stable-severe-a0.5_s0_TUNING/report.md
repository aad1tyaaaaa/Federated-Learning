# Run 20261204-035012_p4_tuning_fedbuff_eta1.0_stable-severe-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 162; wall clock: 601.8 s
- git: baa6ab7002 dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.196 | 94.6/94.71 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.228 | 46.82/46.82 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.248 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.241 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.7407 over a 600.0 s budget; final accuracy 0.8234
- time to target 0.7: 75.8 s
- accepted updates per client: {'0': 179, '1': 90, '2': 37, '3': 18}
- traffic: down 2182.5 MB (method extras 0.0), up 2156.0 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.469, p50 1, p95 7, max 11; per client: c0 mean 0.385 / p95 1 / max 2 (n=179), c1 mean 1.322 / p95 2 / max 3 (n=90), c2 mean 3.838 / p95 5 / max 5 (n=37), c3 mean 8.111 / p95 11 / max 11 (n=18)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 76.28 ms = 1.0x (1.0x), c1 168.32 ms = 2.206x (2.0x), c2 399.8 ms = 5.241x (4.0x), c3 784.93 ms = 10.29x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 9.5 | 0.2638 | 2.7790 |
| 3 | 17.8 | 0.4338 | 1.5934 |
| 5 | 25.1 | 0.4254 | 1.3838 |
| 7 | 32.4 | 0.5140 | 1.3234 |
| 8 | 37.3 | 0.6034 | 1.1255 |
| 10 | 44.1 | 0.6360 | 0.9657 |
| 12 | 52.5 | 0.6542 | 0.9100 |
| 14 | 59.6 | 0.6282 | 1.0545 |
| 16 | 67.0 | 0.6676 | 0.8905 |
| 18 | 75.8 | 0.7150 | 0.7631 |
| 21 | 84.7 | 0.6870 | 0.8145 |
| 23 | 92.2 | 0.6924 | 0.8156 |
| 25 | 101.5 | 0.6762 | 0.9718 |
| 28 | 110.9 | 0.7172 | 0.7667 |
| 30 | 118.0 | 0.6982 | 0.8273 |
| 32 | 125.2 | 0.7338 | 0.7477 |
| 34 | 134.6 | 0.7168 | 0.8195 |
| 37 | 143.9 | 0.7678 | 0.6133 |
| 39 | 150.3 | 0.7344 | 0.7254 |
| 41 | 156.9 | 0.7458 | 0.7035 |
| 43 | 166.8 | 0.7550 | 0.7441 |
| 45 | 171.2 | 0.7688 | 0.6801 |
| 47 | 180.2 | 0.7274 | 0.8319 |
| 50 | 189.9 | 0.7440 | 0.6671 |
| 52 | 199.1 | 0.7752 | 0.6184 |
| 54 | 203.4 | 0.7942 | 0.5488 |
| 56 | 213.4 | 0.7668 | 0.6919 |
| 58 | 220.5 | 0.7062 | 0.8310 |
| 60 | 228.4 | 0.7274 | 0.7135 |
| 63 | 237.2 | 0.7712 | 0.6346 |
| 65 | 246.6 | 0.7800 | 0.6425 |
| 68 | 255.8 | 0.7876 | 0.5883 |
| 70 | 263.3 | 0.7848 | 0.5552 |
| 72 | 270.1 | 0.7926 | 0.5634 |
| 74 | 278.3 | 0.7844 | 0.5643 |
| 76 | 287.6 | 0.7464 | 0.7839 |
| 78 | 293.9 | 0.7894 | 0.5668 |
| 80 | 300.5 | 0.7674 | 0.6293 |
| 82 | 307.9 | 0.7958 | 0.5919 |
| 84 | 314.1 | 0.8028 | 0.5283 |
| 86 | 323.3 | 0.7848 | 0.6125 |
| 89 | 332.7 | 0.7894 | 0.6231 |
| 92 | 342.1 | 0.8164 | 0.4964 |
| 94 | 351.4 | 0.7540 | 0.7689 |
| 97 | 360.7 | 0.7926 | 0.5630 |
| 99 | 367.1 | 0.8128 | 0.5075 |
| 101 | 374.4 | 0.8220 | 0.4802 |
| 103 | 382.5 | 0.8080 | 0.5134 |
| 105 | 391.0 | 0.8230 | 0.4822 |
| 107 | 395.2 | 0.7962 | 0.5372 |
| 109 | 404.5 | 0.7786 | 0.6596 |
| 111 | 410.8 | 0.7910 | 0.5975 |
| 113 | 420.1 | 0.7870 | 0.6355 |
| 116 | 427.9 | 0.8084 | 0.5080 |
| 118 | 437.5 | 0.7918 | 0.6181 |
| 120 | 444.6 | 0.7754 | 0.6458 |
| 122 | 453.6 | 0.7952 | 0.5385 |
| 125 | 462.1 | 0.8014 | 0.5186 |
| 127 | 470.2 | 0.8150 | 0.5130 |
| 129 | 478.0 | 0.7756 | 0.6270 |
| 132 | 487.9 | 0.8264 | 0.4677 |
| 134 | 495.4 | 0.8036 | 0.5449 |
| 136 | 502.6 | 0.8390 | 0.4504 |
| 138 | 512.4 | 0.8292 | 0.4685 |
| 141 | 519.9 | 0.8148 | 0.5120 |
| 143 | 529.7 | 0.7932 | 0.5818 |
| 145 | 536.8 | 0.7784 | 0.6502 |
| 147 | 545.0 | 0.8052 | 0.5062 |
| 150 | 553.5 | 0.8214 | 0.4955 |
| 152 | 563.4 | 0.7882 | 0.6309 |
| 154 | 570.5 | 0.8130 | 0.5197 |
| 157 | 579.7 | 0.8138 | 0.4753 |
| 159 | 587.9 | 0.8180 | 0.5088 |
| 162 | 597.7 | 0.8234 | 0.4782 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 179 | 0.57 | 0.00 | 1.91 | 0.57 | 3.07 | 0.04 |
| c1 | 90 | 1.17 | 0.00 | 4.21 | 1.17 | 6.57 | 0.04 |
| c2 | 37 | 2.89 | 0.00 | 9.99 | 2.90 | 15.80 | 0.04 |
| c3 | 18 | 5.77 | 0.00 | 19.62 | 5.85 | 31.24 | 0.04 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 76 | 72.85 |
| c1 | 2.0 | 2.21 | 168 | 140.84 |
| c2 | 4.0 | 5.24 | 400 | 293.94 |
| c3 | 8.0 | 10.29 | 785 | 579.97 |

Round time: None; aggregation: {'median': 0.023, 'total': 3.76}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 328, 'accepted': 324, 'commits': 162, 'eval_skipped': 161, 'leaves': 4}
- traffic: sent 2182.5 MB, received 2156.0 MB
- peak memory (MB): clients {'c0': 321.1, 'c1': 326.9, 'c2': 321.3, 'c3': 319.5}, server 571.7
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.381 cores, max 1.013; top claude-desktop 0.192, cinnamon 0.076, Xorg 0.065, claude 0.013, mintreport-tray 0.012

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
