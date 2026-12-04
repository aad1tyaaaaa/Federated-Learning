# Run 20261204-180350_p55_add_check_add_th6.0_eps0.5_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 23; wall clock: 601.0 s
- git: 530ff33d3d dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.185 | 94.44/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.228 | 46.8/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.242 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.217 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.5029 over a 600.0 s budget; final accuracy 0.6944
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 21, '1': 7, '2': 1, '3': 2}
- traffic: down 348.3 MB (method extras 0.0), up 348.3 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=21), c1 mean 0.0 / p95 0 / max 0 (n=7), c2 mean 0.0 / p95 0 / max 0 (n=1), c3 mean 0.0 / p95 0 / max 0 (n=2)
- rejected updates by reason: {'late': 20}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 66.71 ms = 0.993x (1.0x), c1 67.71 ms = 1.007x (1.0x), c2 286.84 ms = 4.268x (2.0x), c3 612.0 ms = 9.106x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 21.9 | 0.3058 | 1.9433 |
| 2 | 31.9 | 0.2562 | 2.3931 |
| 3 | 39.6 | 0.3436 | 2.4687 |
| 4 | 51.2 | 0.2822 | 2.8825 |
| 5 | 126.8 | 0.4478 | 2.0739 |
| 6 | 200.4 | 0.5006 | 1.9012 |
| 7 | 283.2 | 0.4914 | 1.8618 |
| 8 | 292.1 | 0.3668 | 2.3686 |
| 9 | 301.5 | 0.5342 | 1.7850 |
| 10 | 322.2 | 0.6428 | 0.9941 |
| 11 | 336.8 | 0.6642 | 0.9061 |
| 12 | 354.1 | 0.6552 | 1.0397 |
| 13 | 379.2 | 0.5276 | 1.4963 |
| 14 | 387.9 | 0.5156 | 1.3637 |
| 15 | 413.1 | 0.5902 | 1.2894 |
| 16 | 432.0 | 0.5382 | 1.3899 |
| 17 | 439.5 | 0.5670 | 1.4187 |
| 18 | 448.0 | 0.5882 | 1.4961 |
| 19 | 456.0 | 0.5980 | 1.2489 |
| 20 | 464.3 | 0.5464 | 1.4716 |
| 21 | 472.6 | 0.6302 | 1.2321 |
| 22 | 508.9 | 0.6748 | 0.9006 |
| 23 | 547.8 | 0.6944 | 0.8591 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 21 | 3.00 | 0.00 | 1.67 | 3.22 | 7.95 | 3.96 |
| c1 | 7 | 6.96 | 0.00 | 1.69 | 6.79 | 17.27 | 2.39 |
| c2 | 1 | 12.69 | 0.00 | 7.17 | 17.17 | 37.03 |  |
| c3 | 2 | 25.16 | 0.00 | 15.30 | 21.74 | 62.20 | 105.55 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.99 | 67 | 78.85 |
| c1 | 1.0 | 1.00 | 68 | 79.09 |
| c2 | 2.0 | 4.24 | 287 | 158.56 |
| c3 | 4.0 | 9.04 | 612 | 327.11 |

Round time: {'median': 14.472, 'min': 7.444, 'max': 64.903}; aggregation: {'median': 0.0202, 'total': 0.708}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3193, 'max': 0.5293}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.51 | 0.51 | True | good |
| 1 | c1 | link | 0.0 | 0.46 | 0.46 | True | good |
| 2 | c2 | link | 0.0 | 0.44 | 0.44 | True | good |
| 3 | c3 | link | 0.0 | 0.53 | 0.53 | True | good |
| 4 | c0 | link | 10.0 | 10.40 | 0.40 | True | bad |
| 5 | c0 | link | 20.0 | 20.31 | 0.31 | True | good |
| 6 | c0 | link | 50.0 | 50.31 | 0.31 | True | bad |
| 7 | c1 | link | 70.0 | 70.40 | 0.40 | True | bad |
| 8 | c3 | link | 70.0 | 70.39 | 0.39 | True | bad |
| 9 | c1 | link | 80.0 | 80.34 | 0.34 | True | good |
| 10 | c2 | link | 80.0 | 80.35 | 0.35 | True | bad |
| 11 | c1 | link | 90.0 | 90.31 | 0.31 | True | bad |
| 12 | c0 | link | 110.0 | 110.18 | 0.18 | True | good |
| 13 | c0 | link | 130.0 | 130.22 | 0.22 | True | bad |
| 14 | c2 | link | 130.0 | 130.25 | 0.25 | True | good |
| 15 | c3 | link | 140.0 | 140.35 | 0.35 | True | good |
| 16 | c1 | link | 150.0 | 150.31 | 0.31 | True | good |
| 17 | c1 | pause | 150.0 | 150.41 | 0.41 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.32 | 0.32 | True | bad |
| 20 | c2 | link | 200.0 | 200.31 | 0.31 | True | bad |
| 21 | c1 | link | 240.0 | 240.33 | 0.33 | True | good |
| 22 | c0 | link | 250.0 | 250.32 | 0.32 | True | good |
| 23 | c1 | link | 250.0 | 250.31 | 0.31 | True | bad |
| 24 | c2 | link | 250.0 | 250.32 | 0.32 | True | good |
| 25 | c1 | link | 260.0 | 260.39 | 0.39 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.33 | 0.33 | True |  |
| 27 | c2 | link | 290.0 | 290.32 | 0.32 | True | bad |
| 28 | c1 | link | 300.0 | 300.23 | 0.23 | True | bad |
| 29 | c2 | link | 300.0 | 300.24 | 0.24 | True | good |
| 30 | c1 | link | 310.0 | 310.35 | 0.35 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.34 | 0.34 | True |  |
| 32 | c3 | link | 330.0 | 330.16 | 0.16 | True | bad |
| 33 | c1 | link | 350.0 | 350.33 | 0.33 | True | bad |
| 34 | c3 | pause | 420.0 | 420.11 | 0.11 |  |  |
| 35 | c2 | link | 430.0 | 430.31 | 0.31 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.14 | 0.14 | True | good |
| 38 | c3 | unpause | 450.0 | 450.19 | 0.19 | True |  |
| 39 | c1 | link | 460.0 | 460.15 | 0.15 | True | bad |
| 40 | c2 | link | 460.0 | 460.17 | 0.17 | True | good |
| 41 | c1 | link | 500.0 | 500.31 | 0.31 | True | good |
| 42 | c0 | link | 520.0 | 520.32 | 0.32 | True | bad |
| 43 | c1 | link | 540.0 | 540.32 | 0.32 | True | bad |
| 44 | c2 | link | 540.0 | 540.33 | 0.33 | True | bad |
| 45 | c2 | link | 550.0 | 550.13 | 0.13 | True | good |
| 46 | c1 | link | 560.0 | 560.30 | 0.30 | True | good |
| 47 | c2 | link | 570.0 | 570.33 | 0.33 | True | bad |
| 48 | c1 | link | 580.0 | 580.32 | 0.32 | True | bad |
| 49 | c2 | link | 580.0 | 580.33 | 0.33 | True | good |
| 50 | c3 | link | 590.0 | 590.31 | 0.31 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 51, 'accepted': 31, 'expired': 19, 'commits': 23, 'rejected_late': 20, 'eval_skipped': 9, 'probes_sent': 69, 'probes_answered': 68, 'rounds_skipped': 6, 'leaves': 6, 'rejoins': 3}
- traffic: sent 348.3 MB, received 348.3 MB
- peak memory (MB): clients {'c0': 329.3, 'c1': 338.0, 'c2': 328.3, 'c3': 320.3}, server 503.3
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.492 cores, max 2.301; top Isolated Web Co 0.149, firefox-bin 0.118, claude-desktop 0.063, cinnamon 0.056, Xorg 0.033

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
