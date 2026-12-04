# Run 20261204-135639_p5_tuning_add_th1.5_eps0.5_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 39; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.222 | 94.57/94.71 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.22 | 46.83/46.83 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.228 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.213 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.4810 over a 600.0 s budget; final accuracy 0.6842
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 37, '1': 1, '2': 2}
- traffic: down 386.0 MB (method extras 0.0), up 372.7 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=37), c1 mean 0.0 / p95 0 / max 0 (n=1), c2 mean 0.0 / p95 0 / max 0 (n=2)
- rejected updates by reason: {'late': 16}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 75.84 ms = 1.019x (1.0x), c1 73.02 ms = 0.981x (1.0x), c2 310.35 ms = 4.17x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 30.8 | 0.2294 | 2.8553 |
| 2 | 37.2 | 0.2920 | 2.8780 |
| 3 | 45.9 | 0.2890 | 2.3420 |
| 4 | 118.0 | 0.3850 | 2.4156 |
| 5 | 124.1 | 0.4352 | 2.2016 |
| 6 | 197.7 | 0.4972 | 1.7212 |
| 7 | 260.8 | 0.4706 | 2.0955 |
| 8 | 269.9 | 0.4478 | 2.0573 |
| 9 | 278.2 | 0.4516 | 2.1034 |
| 10 | 286.0 | 0.4446 | 1.9215 |
| 11 | 295.8 | 0.4822 | 2.0061 |
| 12 | 304.2 | 0.4634 | 1.9899 |
| 13 | 313.6 | 0.4934 | 1.9814 |
| 14 | 321.5 | 0.4988 | 2.0304 |
| 15 | 329.7 | 0.5182 | 1.7500 |
| 16 | 338.2 | 0.4744 | 2.0146 |
| 17 | 345.8 | 0.5368 | 1.7311 |
| 18 | 354.5 | 0.4874 | 1.8556 |
| 19 | 363.0 | 0.4766 | 2.1462 |
| 20 | 372.0 | 0.5314 | 1.8749 |
| 21 | 379.5 | 0.5556 | 1.8588 |
| 22 | 387.9 | 0.5708 | 1.7662 |
| 23 | 397.0 | 0.5454 | 1.8950 |
| 24 | 405.7 | 0.5602 | 1.7725 |
| 25 | 412.4 | 0.5608 | 1.6637 |
| 26 | 420.1 | 0.6362 | 1.4516 |
| 27 | 428.7 | 0.5846 | 1.6572 |
| 28 | 437.2 | 0.6022 | 1.5769 |
| 29 | 444.3 | 0.5808 | 1.8348 |
| 30 | 453.0 | 0.5868 | 1.8198 |
| 31 | 461.9 | 0.5666 | 1.7441 |
| 32 | 470.1 | 0.6114 | 1.6303 |
| 33 | 477.8 | 0.5722 | 1.6646 |
| 34 | 486.2 | 0.5772 | 1.7978 |
| 35 | 494.7 | 0.6534 | 1.4328 |
| 36 | 503.1 | 0.6274 | 1.5205 |
| 37 | 511.7 | 0.6114 | 1.5998 |
| 38 | 519.7 | 0.6450 | 1.4087 |
| 39 | 568.5 | 0.6842 | 0.7901 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 37 | 3.13 | 0.00 | 1.90 | 3.20 | 8.43 | 0.02 |
| c1 | 1 | 6.25 | 0.00 | 1.82 | 13.03 | 21.11 | 27.78 |
| c2 | 2 | 15.02 | 0.00 | 7.76 | 13.15 | 35.93 | 18.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 76 | 78.85 |
| c1 | 1.0 | 0.96 | 73 | 79.09 |
| c2 | 2.0 | 4.09 | 310 | 158.56 |

Round time: {'median': 8.466, 'min': 6.055, 'max': 38.663}; aggregation: {'median': 0.0187, 'total': 0.774}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3276, 'max': 0.4625}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.39 | 0.39 | True | good |
| 1 | c1 | link | 0.0 | 0.32 | 0.32 | True | good |
| 2 | c2 | link | 0.0 | 0.34 | 0.34 | True | good |
| 3 | c3 | link | 0.0 | 0.38 | 0.38 | True | good |
| 4 | c0 | link | 10.0 | 10.35 | 0.35 | True | bad |
| 5 | c0 | link | 20.0 | 20.35 | 0.35 | True | good |
| 6 | c0 | link | 50.0 | 50.14 | 0.14 | True | bad |
| 7 | c1 | link | 70.0 | 70.41 | 0.41 | True | bad |
| 8 | c3 | link | 70.0 | 70.40 | 0.40 | True | bad |
| 9 | c1 | link | 80.0 | 80.33 | 0.33 | True | good |
| 10 | c2 | link | 80.0 | 80.33 | 0.33 | True | bad |
| 11 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 12 | c0 | link | 110.0 | 110.33 | 0.33 | True | good |
| 13 | c0 | link | 130.0 | 130.17 | 0.17 | True | bad |
| 14 | c2 | link | 130.0 | 130.16 | 0.16 | True | good |
| 15 | c3 | link | 140.0 | 140.34 | 0.34 | True | good |
| 16 | c1 | link | 150.0 | 150.34 | 0.34 | True | good |
| 17 | c1 | pause | 150.0 | 150.46 | 0.46 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 20 | c2 | link | 200.0 | 200.14 | 0.14 | True | bad |
| 21 | c1 | link | 240.0 | 240.33 | 0.33 | True | good |
| 22 | c0 | link | 250.0 | 250.35 | 0.35 | True | good |
| 23 | c1 | link | 250.0 | 250.38 | 0.38 | True | bad |
| 24 | c2 | link | 250.0 | 250.35 | 0.35 | True | good |
| 25 | c1 | link | 260.0 | 260.32 | 0.32 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.35 | 0.35 | True |  |
| 27 | c2 | link | 290.0 | 290.15 | 0.15 | True | bad |
| 28 | c1 | link | 300.0 | 300.15 | 0.15 | True | bad |
| 29 | c2 | link | 300.0 | 300.14 | 0.14 | True | good |
| 30 | c1 | link | 310.0 | 310.15 | 0.15 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.15 | 0.15 | True |  |
| 32 | c3 | link | 330.0 | 330.33 | 0.33 | True | bad |
| 33 | c1 | link | 350.0 | 350.14 | 0.14 | True | bad |
| 34 | c3 | pause | 420.0 | 420.12 | 0.12 |  |  |
| 35 | c2 | link | 430.0 | 430.40 | 0.40 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.16 | 0.16 | True | good |
| 38 | c3 | unpause | 450.0 | 450.25 | 0.25 | True |  |
| 39 | c1 | link | 460.0 | 460.33 | 0.33 | True | bad |
| 40 | c2 | link | 460.0 | 460.32 | 0.32 | True | good |
| 41 | c1 | link | 500.0 | 500.32 | 0.32 | True | good |
| 42 | c0 | link | 520.0 | 520.34 | 0.34 | True | bad |
| 43 | c1 | link | 540.0 | 540.34 | 0.34 | True | bad |
| 44 | c2 | link | 540.0 | 540.35 | 0.35 | True | bad |
| 45 | c2 | link | 550.0 | 550.33 | 0.33 | True | good |
| 46 | c1 | link | 560.0 | 560.33 | 0.33 | True | good |
| 47 | c2 | link | 570.0 | 570.16 | 0.16 | True | bad |
| 48 | c1 | link | 580.0 | 580.19 | 0.19 | True | bad |
| 49 | c2 | link | 580.0 | 580.23 | 0.23 | True | good |
| 50 | c3 | link | 590.0 | 590.33 | 0.33 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 58, 'expired': 17, 'rounds_skipped': 13, 'rejected_late': 16, 'accepted': 40, 'commits': 39, 'eval_skipped': 34, 'leaves': 7, 'rejoins': 3}
- traffic: sent 386.0 MB, received 372.7 MB
- peak memory (MB): clients {'c0': 318.6, 'c1': 322.4, 'c2': 315.5, 'c3': 298.3}, server 493.7
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.476 cores, max 0.974; top claude-desktop 0.23, cinnamon 0.1, Xorg 0.076, claude 0.023, mintreport-tray 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
