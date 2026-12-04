# Run 20261204-160531_p5_dev_fedbuff_harsh_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 49; wall clock: 601.0 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.193 | 94.67/94.71 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.315 | 46.84/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.206 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.256 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.6338 over a 600.0 s budget; final accuracy 0.7326
- time to target 0.7: 279.2 s
- accepted updates per client: {'0': 52, '1': 25, '2': 15, '3': 7}
- traffic: down 678.7 MB (method extras 0.0), up 658.8 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.394, p50 1, p95 5, max 9; per client: c0 mean 0.385 / p95 1 / max 1 (n=52), c1 mean 1.56 / p95 3 / max 4 (n=25), c2 mean 2.8 / p95 7 / max 7 (n=15), c3 mean 5.286 / p95 9 / max 9 (n=7)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 68.66 ms = 1.005x (1.0x), c1 68.03 ms = 0.995x (1.0x), c2 210.8 ms = 3.084x (2.0x), c3 444.31 ms = 6.501x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 11.2 | 0.4134 | 1.9418 |
| 2 | 25.7 | 0.3890 | 1.7410 |
| 3 | 37.9 | 0.3134 | 2.4354 |
| 4 | 41.2 | 0.3498 | 2.0260 |
| 5 | 53.6 | 0.4608 | 1.4601 |
| 6 | 68.0 | 0.5398 | 1.3811 |
| 7 | 72.7 | 0.5678 | 1.2382 |
| 8 | 93.0 | 0.6366 | 1.0108 |
| 9 | 121.4 | 0.4796 | 1.5191 |
| 10 | 128.7 | 0.5222 | 1.3143 |
| 11 | 148.0 | 0.4822 | 1.6878 |
| 12 | 167.5 | 0.4908 | 1.7808 |
| 13 | 182.2 | 0.5396 | 1.1574 |
| 14 | 196.2 | 0.6492 | 0.9313 |
| 15 | 217.1 | 0.6466 | 0.9414 |
| 16 | 241.4 | 0.6592 | 0.9204 |
| 17 | 255.5 | 0.6750 | 0.8475 |
| 18 | 263.6 | 0.6780 | 0.8309 |
| 19 | 273.8 | 0.6414 | 1.0124 |
| 20 | 279.2 | 0.7354 | 0.7794 |
| 21 | 289.6 | 0.6684 | 0.9515 |
| 22 | 297.7 | 0.6820 | 0.8491 |
| 23 | 313.2 | 0.6574 | 1.0807 |
| 24 | 320.4 | 0.6818 | 0.8952 |
| 25 | 327.8 | 0.6870 | 0.8103 |
| 26 | 335.7 | 0.7060 | 0.8489 |
| 27 | 342.0 | 0.7236 | 0.7273 |
| 28 | 351.1 | 0.6850 | 0.9183 |
| 29 | 359.3 | 0.7068 | 0.8693 |
| 30 | 367.3 | 0.7226 | 0.7894 |
| 31 | 375.1 | 0.7422 | 0.7350 |
| 32 | 391.8 | 0.6992 | 0.9325 |
| 33 | 401.9 | 0.6546 | 0.9926 |
| 34 | 406.9 | 0.7184 | 0.8059 |
| 35 | 421.9 | 0.7284 | 0.8351 |
| 36 | 435.7 | 0.7022 | 0.8287 |
| 37 | 446.1 | 0.7000 | 0.8698 |
| 38 | 453.2 | 0.7514 | 0.6847 |
| 39 | 469.5 | 0.7168 | 0.8774 |
| 40 | 478.3 | 0.7464 | 0.7143 |
| 41 | 487.6 | 0.7322 | 0.7860 |
| 42 | 496.0 | 0.7316 | 0.8408 |
| 43 | 505.0 | 0.7664 | 0.7077 |
| 44 | 517.1 | 0.7078 | 0.8546 |
| 45 | 523.0 | 0.7488 | 0.7146 |
| 46 | 547.1 | 0.7308 | 0.7118 |
| 47 | 556.3 | 0.7446 | 0.6502 |
| 48 | 573.4 | 0.7380 | 0.6678 |
| 49 | 591.1 | 0.7326 | 0.6803 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 52 | 3.24 | 0.00 | 1.72 | 3.29 | 8.32 | 0.04 |
| c1 | 25 | 6.95 | 0.00 | 1.70 | 6.83 | 19.39 | 0.03 |
| c2 | 15 | 13.05 | 0.00 | 5.27 | 14.55 | 34.77 | 0.04 |
| c3 | 7 | 24.06 | 0.00 | 11.11 | 28.74 | 59.18 | 0.03 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 69 | 78.85 |
| c1 | 1.0 | 0.99 | 68 | 79.09 |
| c2 | 2.0 | 3.07 | 211 | 158.56 |
| c3 | 4.0 | 6.47 | 444 | 327.11 |

Round time: None; aggregation: {'median': 0.0184, 'total': 1.047}

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.1853, 'max': 0.3543}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.21 | 0.21 | True | good |
| 1 | c1 | link | 0.0 | 0.19 | 0.19 | True | good |
| 2 | c2 | link | 0.0 | 0.23 | 0.23 | True | good |
| 3 | c3 | link | 0.0 | 0.22 | 0.22 | True | good |
| 4 | c0 | link | 10.0 | 10.13 | 0.13 | True | bad |
| 5 | c0 | link | 20.0 | 20.33 | 0.33 | True | good |
| 6 | c0 | link | 50.0 | 50.29 | 0.29 | True | bad |
| 7 | c1 | link | 70.0 | 70.20 | 0.20 | True | bad |
| 8 | c3 | link | 70.0 | 70.20 | 0.20 | True | bad |
| 9 | c1 | link | 80.0 | 80.24 | 0.24 | True | good |
| 10 | c2 | link | 80.0 | 80.25 | 0.25 | True | bad |
| 11 | c1 | link | 90.0 | 90.15 | 0.15 | True | bad |
| 12 | c0 | link | 110.0 | 110.32 | 0.32 | True | good |
| 13 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 14 | c2 | link | 130.0 | 130.34 | 0.34 | True | good |
| 15 | c3 | link | 140.0 | 140.15 | 0.15 | True | good |
| 16 | c1 | link | 150.0 | 150.14 | 0.14 | True | good |
| 17 | c1 | pause | 150.0 | 150.22 | 0.22 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.32 | 0.32 | True | bad |
| 20 | c2 | link | 200.0 | 200.33 | 0.33 | True | bad |
| 21 | c1 | link | 240.0 | 240.33 | 0.33 | True | good |
| 22 | c0 | link | 250.0 | 250.17 | 0.17 | True | good |
| 23 | c1 | link | 250.0 | 250.14 | 0.14 | True | bad |
| 24 | c2 | link | 250.0 | 250.15 | 0.15 | True | good |
| 25 | c1 | link | 260.0 | 260.13 | 0.13 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.14 | 0.14 | True |  |
| 27 | c2 | link | 290.0 | 290.13 | 0.13 | True | bad |
| 28 | c1 | link | 300.0 | 300.18 | 0.18 | True | bad |
| 29 | c2 | link | 300.0 | 300.15 | 0.15 | True | good |
| 30 | c1 | link | 310.0 | 310.16 | 0.16 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.13 | 0.13 | True |  |
| 32 | c3 | link | 330.0 | 330.31 | 0.30 | True | bad |
| 33 | c1 | link | 350.0 | 350.13 | 0.13 | True | bad |
| 34 | c3 | pause | 420.0 | 420.12 | 0.12 |  |  |
| 35 | c2 | link | 430.0 | 430.15 | 0.15 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.16 | 0.16 | True | good |
| 38 | c3 | unpause | 450.0 | 450.18 | 0.18 | True |  |
| 39 | c1 | link | 460.0 | 460.33 | 0.33 | True | bad |
| 40 | c2 | link | 460.0 | 460.32 | 0.32 | True | good |
| 41 | c1 | link | 500.0 | 500.13 | 0.13 | True | good |
| 42 | c0 | link | 520.0 | 520.30 | 0.30 | True | bad |
| 43 | c1 | link | 540.0 | 540.25 | 0.25 | True | bad |
| 44 | c2 | link | 540.0 | 540.26 | 0.26 | True | bad |
| 45 | c2 | link | 550.0 | 550.15 | 0.15 | True | good |
| 46 | c1 | link | 560.0 | 560.15 | 0.15 | True | good |
| 47 | c2 | link | 570.0 | 570.18 | 0.18 | True | bad |
| 48 | c1 | link | 580.0 | 580.29 | 0.29 | True | bad |
| 49 | c2 | link | 580.0 | 580.30 | 0.30 | True | good |
| 50 | c3 | link | 590.0 | 590.34 | 0.34 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 104, 'accepted': 99, 'commits': 49, 'eval_skipped': 22, 'leaves': 3, 'cancelled': 3, 'rejoins': 3, 'accepted_resend': 2}
- traffic: sent 678.7 MB, received 658.8 MB
- peak memory (MB): clients {'c1': 332.7, 'c3': 337.8}, server 584.7
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.833 cores, max 3.329; top firefox-bin 0.254, Isolated Web Co 0.188, claude-desktop 0.093, cinnamon 0.073, WebExtensions 0.051

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
