# Run 20261204-145504_p5_tuning_add_th1.5_eps1.0_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 37; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.189 | 94.69/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.213 | 46.52/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.217 | 18.26/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.204 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.5179 over a 600.0 s budget; final accuracy 0.6008
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 34, '1': 6}
- traffic: down 372.7 MB (method extras 0.0), up 359.4 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=34), c1 mean 0.0 / p95 0 / max 0 (n=6)
- rejected updates by reason: {'late': 14}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 67.58 ms = 1.029x (1.0x), c1 63.81 ms = 0.971x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 7.8 | 0.3022 | 2.8253 |
| 2 | 21.1 | 0.2632 | 2.8251 |
| 3 | 33.6 | 0.3548 | 2.5193 |
| 4 | 41.3 | 0.3278 | 2.8344 |
| 5 | 55.2 | 0.5220 | 1.2824 |
| 6 | 141.2 | 0.4222 | 1.7577 |
| 7 | 190.3 | 0.3486 | 2.5342 |
| 8 | 217.9 | 0.4816 | 1.6648 |
| 9 | 286.1 | 0.5880 | 1.4292 |
| 10 | 306.5 | 0.6414 | 1.0326 |
| 11 | 323.5 | 0.6608 | 1.0013 |
| 12 | 331.4 | 0.5088 | 1.4836 |
| 13 | 340.1 | 0.5044 | 1.3681 |
| 14 | 348.6 | 0.5554 | 1.3176 |
| 15 | 357.4 | 0.5106 | 1.3953 |
| 16 | 366.1 | 0.5326 | 1.3877 |
| 17 | 373.5 | 0.5544 | 1.4912 |
| 18 | 381.0 | 0.5884 | 1.2141 |
| 19 | 388.7 | 0.5286 | 1.4301 |
| 20 | 396.1 | 0.6238 | 1.1789 |
| 21 | 403.8 | 0.5732 | 1.3079 |
| 22 | 411.8 | 0.5286 | 1.5356 |
| 23 | 421.0 | 0.5830 | 1.4494 |
| 24 | 428.9 | 0.5858 | 1.3451 |
| 25 | 436.0 | 0.6040 | 1.2475 |
| 26 | 444.0 | 0.5812 | 1.4319 |
| 27 | 452.1 | 0.6112 | 1.2665 |
| 28 | 458.5 | 0.6250 | 1.1974 |
| 29 | 466.9 | 0.6600 | 1.1002 |
| 30 | 475.6 | 0.6510 | 1.2026 |
| 31 | 483.3 | 0.6396 | 1.1195 |
| 32 | 491.0 | 0.6168 | 1.3095 |
| 33 | 499.5 | 0.6360 | 1.3341 |
| 34 | 507.9 | 0.5942 | 1.3815 |
| 35 | 516.5 | 0.6418 | 1.1722 |
| 36 | 545.5 | 0.5882 | 1.3191 |
| 37 | 575.8 | 0.6008 | 1.3851 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 34 | 3.23 | 0.00 | 1.69 | 3.18 | 8.36 | 0.02 |
| c1 | 6 | 7.00 | 0.00 | 1.59 | 8.30 | 17.80 | 11.90 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 68 | 78.85 |
| c1 | 1.0 | 0.94 | 64 | 79.09 |

Round time: {'median': 8.473, 'min': 6.417, 'max': 43.691}; aggregation: {'median': 0.0139, 'total': 0.637}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.326, 'max': 0.4434}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.39 | 0.39 | True | good |
| 1 | c1 | link | 0.0 | 0.35 | 0.35 | True | good |
| 2 | c2 | link | 0.0 | 0.38 | 0.38 | True | good |
| 3 | c3 | link | 0.0 | 0.40 | 0.40 | True | good |
| 4 | c0 | link | 10.0 | 10.15 | 0.15 | True | bad |
| 5 | c0 | link | 20.0 | 20.33 | 0.33 | True | good |
| 6 | c0 | link | 50.0 | 50.30 | 0.30 | True | bad |
| 7 | c1 | link | 70.0 | 70.38 | 0.38 | True | bad |
| 8 | c3 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 9 | c1 | link | 80.0 | 80.33 | 0.34 | True | good |
| 10 | c2 | link | 80.0 | 80.33 | 0.33 | True | bad |
| 11 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 12 | c0 | link | 110.0 | 110.33 | 0.33 | True | good |
| 13 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 14 | c2 | link | 130.0 | 130.35 | 0.35 | True | good |
| 15 | c3 | link | 140.0 | 140.33 | 0.33 | True | good |
| 16 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 17 | c1 | pause | 150.0 | 150.44 | 0.44 |  |  |
| 18 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 19 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 20 | c2 | link | 200.0 | 200.37 | 0.37 | True | bad |
| 21 | c1 | link | 240.0 | 240.31 | 0.31 | True | good |
| 22 | c0 | link | 250.0 | 250.16 | 0.16 | True | good |
| 23 | c1 | link | 250.0 | 250.14 | 0.14 | True | bad |
| 24 | c2 | link | 250.0 | 250.13 | 0.13 | True | good |
| 25 | c1 | link | 260.0 | 260.31 | 0.31 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.31 | 0.31 | True |  |
| 27 | c2 | link | 290.0 | 290.13 | 0.13 | True | bad |
| 28 | c1 | link | 300.0 | 300.34 | 0.34 | True | bad |
| 29 | c2 | link | 300.0 | 300.33 | 0.33 | True | good |
| 30 | c1 | link | 310.0 | 310.25 | 0.25 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.23 | 0.23 | True |  |
| 32 | c3 | link | 330.0 | 330.32 | 0.32 | True | bad |
| 33 | c1 | link | 350.0 | 350.32 | 0.32 | True | bad |
| 34 | c3 | pause | 420.0 | 420.11 | 0.11 |  |  |
| 35 | c2 | link | 430.0 | 430.32 | 0.32 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.34 | 0.34 | True | good |
| 38 | c3 | unpause | 450.0 | 450.43 | 0.43 | True |  |
| 39 | c1 | link | 460.0 | 460.33 | 0.33 | True | bad |
| 40 | c2 | link | 460.0 | 460.35 | 0.35 | True | good |
| 41 | c1 | link | 500.0 | 500.31 | 0.30 | True | good |
| 42 | c0 | link | 520.0 | 520.13 | 0.13 | True | bad |
| 43 | c1 | link | 540.0 | 540.32 | 0.32 | True | bad |
| 44 | c2 | link | 540.0 | 540.32 | 0.32 | True | bad |
| 45 | c2 | link | 550.0 | 550.31 | 0.31 | True | good |
| 46 | c1 | link | 560.0 | 560.31 | 0.31 | True | good |
| 47 | c2 | link | 570.0 | 570.32 | 0.32 | True | bad |
| 48 | c1 | link | 580.0 | 580.35 | 0.35 | True | bad |
| 49 | c2 | link | 580.0 | 580.33 | 0.33 | True | good |
| 50 | c3 | link | 590.0 | 590.31 | 0.31 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 57, 'accepted': 40, 'expired': 16, 'commits': 37, 'eval_skipped': 26, 'rejected_late': 14, 'rounds_skipped': 9, 'leaves': 4, 'rejoins': 3}
- traffic: sent 372.7 MB, received 359.4 MB
- peak memory (MB): clients {'c0': 360.8, 'c1': 344.5, 'c3': 308.8}, server 506.8
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.257 cores, max 1.11; top claude-desktop 0.115, cinnamon 0.048, Xorg 0.034, claude 0.023, mintreport-tray 0.014

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
