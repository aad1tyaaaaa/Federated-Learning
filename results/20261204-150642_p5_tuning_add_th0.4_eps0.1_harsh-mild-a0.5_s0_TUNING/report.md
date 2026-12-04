# Run 20261204-150642_p5_tuning_add_th0.4_eps0.1_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 21; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.218 | 94.61/94.68 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.265 | 46.82/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.25 | 18.26/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.234 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.4567 over a 600.0 s budget; final accuracy 0.6032
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 17, '1': 2, '2': 2}
- traffic: down 326.1 MB (method extras 0.0), up 326.1 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=17), c1 mean 0.0 / p95 0 / max 0 (n=2), c2 mean 0.0 / p95 0 / max 0 (n=2)
- rejected updates by reason: {'late': 28}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 64.42 ms = 1.008x (1.0x), c1 63.34 ms = 0.992x (1.0x), c2 291.09 ms = 4.557x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 37.6 | 0.2680 | 3.2309 |
| 2 | 44.5 | 0.2814 | 3.0110 |
| 3 | 120.3 | 0.3112 | 2.5581 |
| 4 | 126.3 | 0.4564 | 1.9023 |
| 5 | 161.0 | 0.4664 | 1.7994 |
| 6 | 196.3 | 0.4798 | 2.2643 |
| 7 | 251.6 | 0.4682 | 2.1160 |
| 8 | 260.2 | 0.4476 | 2.0552 |
| 9 | 269.4 | 0.4624 | 2.0648 |
| 10 | 277.3 | 0.4454 | 1.9178 |
| 11 | 285.1 | 0.4846 | 1.9642 |
| 12 | 314.6 | 0.5440 | 1.2610 |
| 13 | 321.8 | 0.5170 | 1.2724 |
| 14 | 361.6 | 0.5430 | 1.1917 |
| 15 | 369.0 | 0.4890 | 1.4086 |
| 16 | 408.6 | 0.5172 | 1.3165 |
| 17 | 453.4 | 0.5224 | 1.5155 |
| 18 | 461.4 | 0.5528 | 1.3884 |
| 19 | 468.6 | 0.5720 | 1.3391 |
| 20 | 475.8 | 0.5398 | 1.4767 |
| 21 | 537.6 | 0.6032 | 1.3206 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 17 | 2.93 | 0.00 | 1.61 | 3.11 | 7.70 | 0.02 |
| c1 | 2 | 6.63 | 0.00 | 1.58 | 9.66 | 17.89 | 108.75 |
| c2 | 2 | 8.29 | 0.00 | 7.28 | 7.70 | 23.28 | 72.67 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 64 | 78.85 |
| c1 | 1.0 | 0.98 | 63 | 79.09 |
| c2 | 2.0 | 4.52 | 291 | 158.56 |

Round time: {'median': 7.897, 'min': 5.971, 'max': 23.617}; aggregation: {'median': 0.0141, 'total': 0.345}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3214, 'max': 0.4272}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.36 | 0.36 | True | good |
| 1 | c1 | link | 0.0 | 0.38 | 0.38 | True | good |
| 2 | c2 | link | 0.0 | 0.38 | 0.38 | True | good |
| 3 | c3 | link | 0.0 | 0.37 | 0.37 | True | good |
| 4 | c0 | link | 10.0 | 10.32 | 0.32 | True | bad |
| 5 | c0 | link | 20.0 | 20.33 | 0.33 | True | good |
| 6 | c0 | link | 50.0 | 50.15 | 0.15 | True | bad |
| 7 | c1 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 8 | c3 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 9 | c1 | link | 80.0 | 80.33 | 0.33 | True | good |
| 10 | c2 | link | 80.0 | 80.31 | 0.31 | True | bad |
| 11 | c1 | link | 90.0 | 90.31 | 0.31 | True | bad |
| 12 | c0 | link | 110.0 | 110.31 | 0.31 | True | good |
| 13 | c0 | link | 130.0 | 130.32 | 0.32 | True | bad |
| 14 | c2 | link | 130.0 | 130.34 | 0.34 | True | good |
| 15 | c3 | link | 140.0 | 140.31 | 0.31 | True | good |
| 16 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 17 | c1 | pause | 150.0 | 150.42 | 0.42 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.32 | 0.32 | True | bad |
| 20 | c2 | link | 200.0 | 200.30 | 0.30 | True | bad |
| 21 | c1 | link | 240.0 | 240.32 | 0.32 | True | good |
| 22 | c0 | link | 250.0 | 250.36 | 0.36 | True | good |
| 23 | c1 | link | 250.0 | 250.35 | 0.35 | True | bad |
| 24 | c2 | link | 250.0 | 250.35 | 0.35 | True | good |
| 25 | c1 | link | 260.0 | 260.32 | 0.32 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.33 | 0.33 | True |  |
| 27 | c2 | link | 290.0 | 290.13 | 0.13 | True | bad |
| 28 | c1 | link | 300.0 | 300.33 | 0.33 | True | bad |
| 29 | c2 | link | 300.0 | 300.32 | 0.32 | True | good |
| 30 | c1 | link | 310.0 | 310.34 | 0.34 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.34 | 0.34 | True |  |
| 32 | c3 | link | 330.0 | 330.32 | 0.32 | True | bad |
| 33 | c1 | link | 350.0 | 350.32 | 0.32 | True | bad |
| 34 | c3 | pause | 420.0 | 420.11 | 0.11 |  |  |
| 35 | c2 | link | 430.0 | 430.31 | 0.31 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.33 | 0.33 | True | good |
| 38 | c3 | unpause | 450.0 | 450.43 | 0.43 | True |  |
| 39 | c1 | link | 460.0 | 460.32 | 0.32 | True | bad |
| 40 | c2 | link | 460.0 | 460.33 | 0.33 | True | good |
| 41 | c1 | link | 500.0 | 500.33 | 0.33 | True | good |
| 42 | c0 | link | 520.0 | 520.13 | 0.13 | True | bad |
| 43 | c1 | link | 540.0 | 540.15 | 0.15 | True | bad |
| 44 | c2 | link | 540.0 | 540.15 | 0.15 | True | bad |
| 45 | c2 | link | 550.0 | 550.14 | 0.14 | True | good |
| 46 | c1 | link | 560.0 | 560.32 | 0.32 | True | good |
| 47 | c2 | link | 570.0 | 570.32 | 0.32 | True | bad |
| 48 | c1 | link | 580.0 | 580.29 | 0.29 | True | bad |
| 49 | c2 | link | 580.0 | 580.28 | 0.28 | True | good |
| 50 | c3 | link | 590.0 | 590.32 | 0.32 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 50, 'expired': 28, 'rounds_skipped': 26, 'rejected_late': 28, 'accepted': 21, 'commits': 21, 'eval_skipped': 11, 'leaves': 6, 'rejoins': 3}
- traffic: sent 326.1 MB, received 326.1 MB
- peak memory (MB): clients {'c0': 322.5, 'c2': 317.0, 'c3': 304.0}, server 499.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.135 cores, max 0.657; top claude-desktop 0.053, claude 0.025, cinnamon 0.018, mintreport-tray 0.015, Xorg 0.009

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
