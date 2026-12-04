# Run 20261204-141956_p5_tuning_add_th1.5_eps0.1_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 23; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.205 | 94.57/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.212 | 46.83/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.205 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.255 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.4511 over a 600.0 s budget; final accuracy 0.6336
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 17, '1': 5, '2': 2}
- traffic: down 326.1 MB (method extras 0.0), up 319.4 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=17), c1 mean 0.0 / p95 0 / max 0 (n=5), c2 mean 0.0 / p95 0 / max 0 (n=2)
- rejected updates by reason: {'late': 24}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.89 ms = 1.008x (1.0x), c1 71.72 ms = 0.992x (1.0x), c2 310.27 ms = 4.291x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 41.1 | 0.2680 | 3.2309 |
| 2 | 48.1 | 0.2814 | 3.0110 |
| 3 | 131.4 | 0.3112 | 2.5581 |
| 4 | 184.0 | 0.4446 | 1.8992 |
| 5 | 226.4 | 0.3384 | 2.7777 |
| 6 | 251.3 | 0.4534 | 2.0072 |
| 7 | 260.3 | 0.4114 | 2.1093 |
| 8 | 276.9 | 0.5932 | 1.1594 |
| 9 | 284.7 | 0.4546 | 1.5620 |
| 10 | 293.7 | 0.4650 | 1.7398 |
| 11 | 302.8 | 0.4498 | 1.6206 |
| 12 | 310.5 | 0.4900 | 1.6258 |
| 13 | 334.5 | 0.5598 | 1.5471 |
| 14 | 342.2 | 0.5636 | 1.2032 |
| 15 | 375.1 | 0.5744 | 1.1438 |
| 16 | 415.1 | 0.5208 | 1.2488 |
| 17 | 423.0 | 0.6002 | 1.1341 |
| 18 | 456.4 | 0.5178 | 1.4065 |
| 19 | 463.9 | 0.5724 | 1.3182 |
| 20 | 471.8 | 0.5854 | 1.2636 |
| 21 | 507.1 | 0.5904 | 1.4214 |
| 22 | 529.5 | 0.6004 | 1.3394 |
| 23 | 565.2 | 0.6336 | 1.2332 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 17 | 3.04 | 0.00 | 1.82 | 3.15 | 7.96 | 0.03 |
| c1 | 5 | 6.83 | 0.00 | 1.79 | 7.45 | 16.55 | 9.80 |
| c2 | 2 | 13.60 | 0.00 | 7.76 | 11.05 | 32.41 | 199.41 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 73 | 78.85 |
| c1 | 1.0 | 0.98 | 72 | 79.09 |
| c2 | 2.0 | 4.26 | 310 | 158.56 |

Round time: {'median': 8.99, 'min': 7.057, 'max': 33.124}; aggregation: {'median': 0.0201, 'total': 0.507}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3333, 'max': 0.4587}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.36 | 0.36 | True | good |
| 1 | c1 | link | 0.0 | 0.34 | 0.34 | True | good |
| 2 | c2 | link | 0.0 | 0.36 | 0.36 | True | good |
| 3 | c3 | link | 0.0 | 0.33 | 0.33 | True | good |
| 4 | c0 | link | 10.0 | 10.33 | 0.33 | True | bad |
| 5 | c0 | link | 20.0 | 20.33 | 0.33 | True | good |
| 6 | c0 | link | 50.0 | 50.33 | 0.33 | True | bad |
| 7 | c1 | link | 70.0 | 70.36 | 0.36 | True | bad |
| 8 | c3 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 9 | c1 | link | 80.0 | 80.34 | 0.34 | True | good |
| 10 | c2 | link | 80.0 | 80.34 | 0.34 | True | bad |
| 11 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 12 | c0 | link | 110.0 | 110.33 | 0.33 | True | good |
| 13 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 14 | c2 | link | 130.0 | 130.34 | 0.34 | True | good |
| 15 | c3 | link | 140.0 | 140.34 | 0.34 | True | good |
| 16 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 17 | c1 | pause | 150.0 | 150.45 | 0.45 |  |  |
| 18 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 19 | c1 | link | 190.0 | 190.14 | 0.14 | True | bad |
| 20 | c2 | link | 200.0 | 200.33 | 0.33 | True | bad |
| 21 | c1 | link | 240.0 | 240.14 | 0.14 | True | good |
| 22 | c0 | link | 250.0 | 250.34 | 0.34 | True | good |
| 23 | c1 | link | 250.0 | 250.34 | 0.34 | True | bad |
| 24 | c2 | link | 250.0 | 250.35 | 0.35 | True | good |
| 25 | c1 | link | 260.0 | 260.32 | 0.32 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.32 | 0.32 | True |  |
| 27 | c2 | link | 290.0 | 290.14 | 0.14 | True | bad |
| 28 | c1 | link | 300.0 | 300.33 | 0.33 | True | bad |
| 29 | c2 | link | 300.0 | 300.32 | 0.32 | True | good |
| 30 | c1 | link | 310.0 | 310.35 | 0.35 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.34 | 0.34 | True |  |
| 32 | c3 | link | 330.0 | 330.33 | 0.33 | True | bad |
| 33 | c1 | link | 350.0 | 350.32 | 0.32 | True | bad |
| 34 | c3 | pause | 420.0 | 420.06 | 0.06 |  |  |
| 35 | c2 | link | 430.0 | 430.30 | 0.30 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.34 | 0.34 | True | good |
| 38 | c3 | unpause | 450.0 | 450.46 | 0.46 | True |  |
| 39 | c1 | link | 460.0 | 460.14 | 0.14 | True | bad |
| 40 | c2 | link | 460.0 | 460.14 | 0.14 | True | good |
| 41 | c1 | link | 500.0 | 500.15 | 0.15 | True | good |
| 42 | c0 | link | 520.0 | 520.34 | 0.34 | True | bad |
| 43 | c1 | link | 540.0 | 540.17 | 0.17 | True | bad |
| 44 | c2 | link | 540.0 | 540.14 | 0.14 | True | bad |
| 45 | c2 | link | 550.0 | 550.34 | 0.34 | True | good |
| 46 | c1 | link | 560.0 | 560.34 | 0.34 | True | good |
| 47 | c2 | link | 570.0 | 570.31 | 0.31 | True | bad |
| 48 | c1 | link | 580.0 | 580.34 | 0.34 | True | bad |
| 49 | c2 | link | 580.0 | 580.34 | 0.34 | True | good |
| 50 | c3 | link | 590.0 | 590.35 | 0.35 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 49, 'expired': 24, 'rounds_skipped': 21, 'rejected_late': 24, 'accepted': 24, 'commits': 23, 'eval_skipped': 10, 'leaves': 6, 'rejoins': 3}
- traffic: sent 326.1 MB, received 319.4 MB
- peak memory (MB): clients {'c0': 322.8, 'c1': 324.7, 'c2': 315.1, 'c3': 304.2}, server 493.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.473 cores, max 0.993; top claude-desktop 0.234, cinnamon 0.091, Xorg 0.077, claude 0.024, mintreport-tray 0.016

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
