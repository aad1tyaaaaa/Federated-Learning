# Run 20261204-151821_p5_tuning_safa_tau3_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 28; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.196 | 94.68/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.262 | 46.51/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.251 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.28 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.5847 over a 600.0 s budget; final accuracy 0.7118
- time to target 0.7: 577.4 s
- accepted updates per client: {'0': 24, '1': 19, '2': 14, '3': 3}
- traffic: down 472.5 MB (method extras 0.0), up 432.6 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.483, p50 0, p95 2, max 2; per client: c0 mean 0.167 / p95 1 / max 1 (n=24), c1 mean 0.368 / p95 1 / max 1 (n=19), c2 mean 0.857 / p95 2 / max 2 (n=14), c3 mean 2.0 / p95 2 / max 2 (n=3)
- rejected updates by reason: {'stale': 5}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 64.54 ms = 1.002x (1.0x), c1 64.24 ms = 0.998x (1.0x), c2 262.41 ms = 4.075x (2.0x), c3 549.11 ms = 8.528x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 9.4 | 0.4004 | 2.1530 |
| 2 | 34.5 | 0.2542 | 1.9962 |
| 3 | 59.0 | 0.4060 | 1.7068 |
| 4 | 84.2 | 0.4472 | 1.4887 |
| 5 | 109.3 | 0.4200 | 1.4409 |
| 6 | 134.4 | 0.4770 | 1.3999 |
| 7 | 150.3 | 0.4976 | 1.2087 |
| 8 | 175.4 | 0.5888 | 1.1635 |
| 9 | 200.6 | 0.5722 | 1.1621 |
| 10 | 225.7 | 0.5772 | 1.1055 |
| 11 | 240.8 | 0.6188 | 1.0482 |
| 12 | 260.1 | 0.6250 | 0.9823 |
| 13 | 268.6 | 0.6578 | 0.9637 |
| 14 | 293.7 | 0.6680 | 0.9360 |
| 15 | 318.8 | 0.6384 | 0.9205 |
| 16 | 344.0 | 0.6920 | 0.8494 |
| 17 | 369.1 | 0.6852 | 0.8450 |
| 18 | 376.7 | 0.6724 | 0.8466 |
| 19 | 401.9 | 0.6688 | 0.8630 |
| 20 | 416.4 | 0.6824 | 0.8357 |
| 21 | 441.5 | 0.6892 | 0.8023 |
| 22 | 464.6 | 0.6782 | 0.8030 |
| 23 | 489.8 | 0.6812 | 0.8018 |
| 24 | 502.0 | 0.6930 | 0.7954 |
| 25 | 527.1 | 0.6946 | 0.7879 |
| 26 | 552.3 | 0.6992 | 0.7639 |
| 27 | 577.4 | 0.7236 | 0.7542 |
| 28 | 591.3 | 0.7118 | 0.7371 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 24 | 3.52 | 0.00 | 1.61 | 3.45 | 8.54 | 14.14 |
| c1 | 19 | 6.51 | 0.00 | 1.61 | 6.99 | 20.83 | 5.98 |
| c2 | 14 | 12.61 | 0.00 | 6.56 | 12.06 | 31.96 | 4.00 |
| c3 | 3 | 22.13 | 0.01 | 13.73 | 25.15 | 58.95 | 0.56 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 65 | 78.85 |
| c1 | 1.0 | 1.00 | 64 | 79.09 |
| c2 | 2.0 | 4.06 | 262 | 158.56 |
| c3 | 4.0 | 8.51 | 549 | 327.11 |

Round time: {'median': 25.139, 'min': 7.582, 'max': 25.157}; aggregation: {'median': 0.0411, 'total': 1.188}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3208, 'max': 0.4352}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.34 | 0.34 | True | good |
| 1 | c1 | link | 0.0 | 0.35 | 0.35 | True | good |
| 2 | c2 | link | 0.0 | 0.37 | 0.37 | True | good |
| 3 | c3 | link | 0.0 | 0.38 | 0.38 | True | good |
| 4 | c0 | link | 10.0 | 10.29 | 0.29 | True | bad |
| 5 | c0 | link | 20.0 | 20.31 | 0.31 | True | good |
| 6 | c0 | link | 50.0 | 50.32 | 0.32 | True | bad |
| 7 | c1 | link | 70.0 | 70.27 | 0.27 | True | bad |
| 8 | c3 | link | 70.0 | 70.26 | 0.26 | True | bad |
| 9 | c1 | link | 80.0 | 80.33 | 0.33 | True | good |
| 10 | c2 | link | 80.0 | 80.32 | 0.32 | True | bad |
| 11 | c1 | link | 90.0 | 90.32 | 0.32 | True | bad |
| 12 | c0 | link | 110.0 | 110.13 | 0.13 | True | good |
| 13 | c0 | link | 130.0 | 130.15 | 0.15 | True | bad |
| 14 | c2 | link | 130.0 | 130.15 | 0.15 | True | good |
| 15 | c3 | link | 140.0 | 140.33 | 0.33 | True | good |
| 16 | c1 | link | 150.0 | 150.32 | 0.32 | True | good |
| 17 | c1 | pause | 150.0 | 150.42 | 0.42 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.32 | 0.32 | True | bad |
| 20 | c2 | link | 200.0 | 200.31 | 0.31 | True | bad |
| 21 | c1 | link | 240.0 | 240.32 | 0.32 | True | good |
| 22 | c0 | link | 250.0 | 250.31 | 0.31 | True | good |
| 23 | c1 | link | 250.0 | 250.31 | 0.31 | True | bad |
| 24 | c2 | link | 250.0 | 250.30 | 0.30 | True | good |
| 25 | c1 | link | 260.0 | 260.34 | 0.34 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.32 | 0.32 | True |  |
| 27 | c2 | link | 290.0 | 290.31 | 0.31 | True | bad |
| 28 | c1 | link | 300.0 | 300.33 | 0.33 | True | bad |
| 29 | c2 | link | 300.0 | 300.33 | 0.33 | True | good |
| 30 | c1 | link | 310.0 | 310.33 | 0.33 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.33 | 0.33 | True |  |
| 32 | c3 | link | 330.0 | 330.32 | 0.32 | True | bad |
| 33 | c1 | link | 350.0 | 350.32 | 0.32 | True | bad |
| 34 | c3 | pause | 420.0 | 420.07 | 0.07 |  |  |
| 35 | c2 | link | 430.0 | 430.32 | 0.32 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.34 | 0.34 | True | good |
| 38 | c3 | unpause | 450.0 | 450.44 | 0.44 | True |  |
| 39 | c1 | link | 460.0 | 460.34 | 0.34 | True | bad |
| 40 | c2 | link | 460.0 | 460.33 | 0.33 | True | good |
| 41 | c1 | link | 500.0 | 500.30 | 0.30 | True | good |
| 42 | c0 | link | 520.0 | 520.32 | 0.32 | True | bad |
| 43 | c1 | link | 540.0 | 540.33 | 0.33 | True | bad |
| 44 | c2 | link | 540.0 | 540.32 | 0.32 | True | bad |
| 45 | c2 | link | 550.0 | 550.32 | 0.32 | True | good |
| 46 | c1 | link | 560.0 | 560.31 | 0.31 | True | good |
| 47 | c2 | link | 570.0 | 570.33 | 0.33 | True | bad |
| 48 | c1 | link | 580.0 | 580.14 | 0.14 | True | bad |
| 49 | c2 | link | 580.0 | 580.15 | 0.15 | True | good |
| 50 | c3 | link | 590.0 | 590.33 | 0.33 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 73, 'accepted': 60, 'commits': 28, 'eval_skipped': 3, 'cancelled': 9, 'rejected_stale': 5, 'leaves': 3, 'rejoins': 3}
- traffic: sent 472.5 MB, received 432.6 MB
- peak memory (MB): clients {'c1': 333.5}, server 560.6
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.133 cores, max 0.753; top claude-desktop 0.054, claude 0.023, cinnamon 0.018, mintreport-tray 0.014, Xorg 0.009

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
