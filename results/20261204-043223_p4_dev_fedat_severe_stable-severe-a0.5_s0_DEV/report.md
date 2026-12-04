# Run 20261204-043223_p4_dev_fedat_severe_stable-severe-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 90; wall clock: 603.6 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.203 | 94.71/94.7 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.213 | 46.51/46.82 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.257 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.243 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedat; accuracy-time area 0.4652 over a 600.0 s budget; final accuracy 0.6938
- time to target 0.7: 569.9 s
- accepted updates per client: {'0': 77, '1': 76, '2': 16, '3': 16}
- traffic: down 1251.0 MB (method extras 0.0), up 1231.1 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.724, p50 0, p95 5, max 5; per client: c0 mean 0.156 / p95 1 / max 1 (n=77), c1 mean 0.197 / p95 1 / max 1 (n=76), c2 mean 2.062 / p95 3 / max 3 (n=16), c3 mean 4.625 / p95 5 / max 5 (n=16)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 80.62 ms = 1.0x (1.0x), c1 172.28 ms = 2.137x (2.0x), c2 442.1 ms = 5.484x (4.0x), c3 894.12 ms = 11.091x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 88.7 | 0.1654 | 2.2985 |
| 2 | 96.2 | 0.1654 | 2.2985 |
| 3 | 102.6 | 0.1654 | 2.2985 |
| 4 | 109.4 | 0.1654 | 2.2985 |
| 6 | 116.0 | 0.2020 | 2.1431 |
| 7 | 122.8 | 0.2206 | 2.1162 |
| 8 | 129.8 | 0.2186 | 2.1241 |
| 9 | 136.4 | 0.2082 | 2.1416 |
| 10 | 143.3 | 0.2192 | 2.1414 |
| 12 | 150.5 | 0.3500 | 1.7720 |
| 13 | 157.1 | 0.3890 | 1.7481 |
| 14 | 164.0 | 0.3988 | 1.7268 |
| 15 | 170.6 | 0.4008 | 1.7277 |
| 16 | 177.4 | 0.3916 | 1.7439 |
| 18 | 185.1 | 0.4544 | 1.5008 |
| 19 | 191.4 | 0.4988 | 1.4761 |
| 20 | 198.5 | 0.4448 | 1.4821 |
| 21 | 205.1 | 0.4994 | 1.4838 |
| 23 | 215.1 | 0.4812 | 1.3871 |
| 24 | 218.6 | 0.4746 | 1.3939 |
| 25 | 227.2 | 0.5030 | 1.3992 |
| 26 | 233.6 | 0.4826 | 1.3872 |
| 27 | 240.5 | 0.4988 | 1.4008 |
| 29 | 249.9 | 0.4922 | 1.3357 |
| 30 | 254.1 | 0.4898 | 1.3405 |
| 31 | 262.2 | 0.4958 | 1.3081 |
| 32 | 268.6 | 0.4858 | 1.3094 |
| 33 | 275.3 | 0.4908 | 1.3270 |
| 35 | 284.7 | 0.5298 | 1.2299 |
| 36 | 288.6 | 0.5342 | 1.2379 |
| 37 | 296.9 | 0.5310 | 1.2227 |
| 38 | 303.5 | 0.5214 | 1.2421 |
| 39 | 310.2 | 0.5246 | 1.2461 |
| 41 | 319.0 | 0.5714 | 1.1493 |
| 42 | 323.9 | 0.5588 | 1.1685 |
| 43 | 331.6 | 0.5860 | 1.1379 |
| 44 | 337.9 | 0.5700 | 1.1560 |
| 45 | 344.7 | 0.5692 | 1.1594 |
| 47 | 353.0 | 0.5178 | 1.1944 |
| 48 | 358.2 | 0.5260 | 1.1784 |
| 49 | 366.2 | 0.5128 | 1.1860 |
| 50 | 372.6 | 0.5286 | 1.1908 |
| 51 | 379.4 | 0.5316 | 1.1797 |
| 53 | 387.7 | 0.6172 | 1.0799 |
| 54 | 392.6 | 0.6064 | 1.0898 |
| 55 | 400.4 | 0.6052 | 1.1134 |
| 56 | 406.9 | 0.6038 | 1.1015 |
| 57 | 413.7 | 0.6106 | 1.0908 |
| 59 | 421.8 | 0.6100 | 0.9818 |
| 60 | 427.0 | 0.6056 | 0.9883 |
| 61 | 434.6 | 0.6244 | 0.9714 |
| 62 | 440.9 | 0.6176 | 0.9804 |
| 63 | 447.7 | 0.6084 | 0.9897 |
| 65 | 455.9 | 0.6276 | 0.9691 |
| 66 | 461.0 | 0.6196 | 0.9765 |
| 67 | 468.5 | 0.6150 | 0.9831 |
| 68 | 474.9 | 0.6170 | 0.9933 |
| 69 | 481.7 | 0.6202 | 0.9652 |
| 71 | 489.4 | 0.6290 | 0.9307 |
| 72 | 495.0 | 0.6284 | 0.9317 |
| 73 | 502.5 | 0.6342 | 0.9246 |
| 74 | 509.0 | 0.6302 | 0.9300 |
| 75 | 515.6 | 0.6358 | 0.9262 |
| 77 | 523.1 | 0.6274 | 0.9405 |
| 78 | 529.0 | 0.6420 | 0.9211 |
| 79 | 536.2 | 0.6310 | 0.9366 |
| 80 | 542.7 | 0.6372 | 0.9350 |
| 81 | 549.3 | 0.6336 | 0.9339 |
| 83 | 556.6 | 0.6984 | 0.8262 |
| 84 | 562.7 | 0.6866 | 0.8388 |
| 85 | 569.9 | 0.7018 | 0.8245 |
| 86 | 576.4 | 0.6904 | 0.8339 |
| 87 | 583.2 | 0.6946 | 0.8385 |
| 89 | 590.7 | 0.6940 | 0.8264 |
| 90 | 596.6 | 0.6938 | 0.8345 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 77 | 0.59 | 0.00 | 2.02 | 0.59 | 3.21 | 3.52 |
| c1 | 76 | 1.18 | 0.00 | 4.31 | 1.17 | 6.69 | 0.06 |
| c2 | 16 | 2.89 | 0.00 | 11.05 | 2.89 | 16.87 | 17.12 |
| c3 | 16 | 5.78 | 0.00 | 22.35 | 5.82 | 34.03 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 81 | 72.85 |
| c1 | 2.0 | 2.14 | 172 | 140.84 |
| c2 | 4.0 | 5.48 | 442 | 293.94 |
| c3 | 8.0 | 11.09 | 894 | 579.97 |

Round time: None; aggregation: {'median': 0.0593, 'total': 5.3}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 188, 'accepted': 185, 'profiling_updates': 4, 'commits': 90, 'eval_skipped': 89, 'leaves': 4}
- traffic: sent 1251.0 MB, received 1231.1 MB
- peak memory (MB): clients {'c0': 330.1, 'c1': 331.7, 'c2': 325.9, 'c3': 326.2}, server 551.4
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.386 cores, max 0.838; top claude-desktop 0.196, cinnamon 0.077, Xorg 0.065, claude 0.013, mintreport-tray 0.012

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
