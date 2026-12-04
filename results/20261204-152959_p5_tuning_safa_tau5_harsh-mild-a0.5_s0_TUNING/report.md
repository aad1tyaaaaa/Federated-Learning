# Run 20261204-152959_p5_tuning_safa_tau5_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 29; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.194 | 94.63/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.255 | 46.83/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.269 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.273 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.5780 over a 600.0 s budget; final accuracy 0.7284
- time to target 0.7: 511.0 s
- accepted updates per client: {'0': 24, '1': 20, '2': 13, '3': 6}
- traffic: down 472.5 MB (method extras 0.0), up 425.9 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.683, p50 0, p95 3, max 4; per client: c0 mean 0.208 / p95 1 / max 1 (n=24), c1 mean 0.4 / p95 1 / max 1 (n=20), c2 mean 1.077 / p95 3 / max 3 (n=13), c3 mean 2.667 / p95 4 / max 4 (n=6)
- rejected updates by reason: {'stale': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 65.83 ms = 1.016x (1.0x), c1 63.76 ms = 0.984x (1.0x), c2 244.44 ms = 3.772x (2.0x), c3 514.81 ms = 7.945x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 7.8 | 0.4004 | 2.1530 |
| 2 | 33.0 | 0.2542 | 1.9962 |
| 3 | 58.1 | 0.3400 | 1.8426 |
| 4 | 81.6 | 0.4190 | 1.5121 |
| 5 | 89.4 | 0.4596 | 1.4275 |
| 6 | 114.5 | 0.4938 | 1.3728 |
| 7 | 137.6 | 0.4364 | 1.3116 |
| 8 | 162.7 | 0.5020 | 1.3009 |
| 9 | 186.3 | 0.5342 | 1.1958 |
| 10 | 188.2 | 0.5464 | 1.1925 |
| 11 | 213.4 | 0.5810 | 1.1771 |
| 12 | 238.5 | 0.6020 | 1.1203 |
| 13 | 243.2 | 0.6108 | 1.0607 |
| 14 | 261.7 | 0.5644 | 1.0691 |
| 15 | 286.8 | 0.6382 | 1.0009 |
| 16 | 312.0 | 0.6834 | 0.9284 |
| 17 | 337.1 | 0.6338 | 0.9156 |
| 18 | 362.3 | 0.6944 | 0.8685 |
| 19 | 387.4 | 0.6908 | 0.8614 |
| 20 | 403.1 | 0.6780 | 0.8676 |
| 21 | 428.2 | 0.6668 | 0.8813 |
| 22 | 445.9 | 0.6768 | 0.8338 |
| 23 | 471.1 | 0.6818 | 0.8283 |
| 24 | 496.2 | 0.6836 | 0.8101 |
| 25 | 511.0 | 0.7096 | 0.7832 |
| 26 | 528.8 | 0.7126 | 0.7876 |
| 27 | 554.0 | 0.7160 | 0.7882 |
| 28 | 574.2 | 0.7148 | 0.7569 |
| 29 | 579.0 | 0.7284 | 0.7353 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 24 | 3.58 | 0.00 | 1.65 | 3.53 | 8.69 | 11.27 |
| c1 | 20 | 6.46 | 0.00 | 1.59 | 6.97 | 15.33 | 7.98 |
| c2 | 13 | 11.40 | 0.00 | 6.11 | 11.88 | 31.55 | 5.68 |
| c3 | 6 | 21.92 | 0.00 | 12.87 | 25.06 | 62.46 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 66 | 78.85 |
| c1 | 1.0 | 0.97 | 64 | 79.09 |
| c2 | 2.0 | 3.71 | 244 | 158.56 |
| c3 | 4.0 | 7.82 | 515 | 327.11 |

Round time: {'median': 25.14, 'min': 1.971, 'max': 25.158}; aggregation: {'median': 0.0416, 'total': 1.299}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3129, 'max': 0.3764}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.34 | 0.34 | True | good |
| 1 | c1 | link | 0.0 | 0.34 | 0.34 | True | good |
| 2 | c2 | link | 0.0 | 0.34 | 0.34 | True | good |
| 3 | c3 | link | 0.0 | 0.34 | 0.34 | True | good |
| 4 | c0 | link | 10.0 | 10.13 | 0.13 | True | bad |
| 5 | c0 | link | 20.0 | 20.31 | 0.31 | True | good |
| 6 | c0 | link | 50.0 | 50.31 | 0.31 | True | bad |
| 7 | c1 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 8 | c3 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 9 | c1 | link | 80.0 | 80.32 | 0.32 | True | good |
| 10 | c2 | link | 80.0 | 80.32 | 0.32 | True | bad |
| 11 | c1 | link | 90.0 | 90.32 | 0.32 | True | bad |
| 12 | c0 | link | 110.0 | 110.33 | 0.33 | True | good |
| 13 | c0 | link | 130.0 | 130.31 | 0.31 | True | bad |
| 14 | c2 | link | 130.0 | 130.32 | 0.32 | True | good |
| 15 | c3 | link | 140.0 | 140.13 | 0.13 | True | good |
| 16 | c1 | link | 150.0 | 150.14 | 0.14 | True | good |
| 17 | c1 | pause | 150.0 | 150.19 | 0.19 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 20 | c2 | link | 200.0 | 200.31 | 0.31 | True | bad |
| 21 | c1 | link | 240.0 | 240.13 | 0.13 | True | good |
| 22 | c0 | link | 250.0 | 250.16 | 0.16 | True | good |
| 23 | c1 | link | 250.0 | 250.19 | 0.19 | True | bad |
| 24 | c2 | link | 250.0 | 250.16 | 0.16 | True | good |
| 25 | c1 | link | 260.0 | 260.32 | 0.32 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.21 | 0.21 | True |  |
| 27 | c2 | link | 290.0 | 290.26 | 0.26 | True | bad |
| 28 | c1 | link | 300.0 | 300.31 | 0.31 | True | bad |
| 29 | c2 | link | 300.0 | 300.30 | 0.30 | True | good |
| 30 | c1 | link | 310.0 | 310.32 | 0.32 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.31 | 0.31 | True |  |
| 32 | c3 | link | 330.0 | 330.32 | 0.32 | True | bad |
| 33 | c1 | link | 350.0 | 350.31 | 0.31 | True | bad |
| 34 | c3 | pause | 420.0 | 420.10 | 0.10 |  |  |
| 35 | c2 | link | 430.0 | 430.14 | 0.14 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.14 | 0.14 | True | good |
| 38 | c3 | unpause | 450.0 | 450.20 | 0.20 | True |  |
| 39 | c1 | link | 460.0 | 460.33 | 0.33 | True | bad |
| 40 | c2 | link | 460.0 | 460.34 | 0.34 | True | good |
| 41 | c1 | link | 500.0 | 500.15 | 0.15 | True | good |
| 42 | c0 | link | 520.0 | 520.33 | 0.33 | True | bad |
| 43 | c1 | link | 540.0 | 540.16 | 0.16 | True | bad |
| 44 | c2 | link | 540.0 | 540.17 | 0.17 | True | bad |
| 45 | c2 | link | 550.0 | 550.34 | 0.34 | True | good |
| 46 | c1 | link | 560.0 | 560.33 | 0.33 | True | good |
| 47 | c2 | link | 570.0 | 570.32 | 0.32 | True | bad |
| 48 | c1 | link | 580.0 | 580.36 | 0.36 | True | bad |
| 49 | c2 | link | 580.0 | 580.38 | 0.38 | True | good |
| 50 | c3 | link | 590.0 | 590.34 | 0.34 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 71, 'accepted': 63, 'commits': 29, 'eval_skipped': 5, 'leaves': 7, 'cancelled': 4, 'rejoins': 3, 'rejected_stale': 1}
- traffic: sent 472.5 MB, received 425.9 MB
- peak memory (MB): clients {'c0': 315.7, 'c1': 318.8, 'c2': 316.3, 'c3': 320.6}, server 546.4
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.19 cores, max 0.947; top claude-desktop 0.081, cinnamon 0.033, claude 0.024, Xorg 0.019, mintreport-tray 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
