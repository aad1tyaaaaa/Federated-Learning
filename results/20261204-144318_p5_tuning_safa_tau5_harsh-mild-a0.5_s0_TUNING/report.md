# Run 20261204-144318_p5_tuning_safa_tau5_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 28; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.257 | 94.72/94.68 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.249 | 46.8/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.246 | 18.25/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.268 | 8.78/8.74 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.5641 over a 600.0 s budget; final accuracy 0.7158
- time to target 0.7: 504.6 s
- accepted updates per client: {'0': 24, '1': 17, '2': 11, '3': 5}
- traffic: down 412.6 MB (method extras 0.0), up 392.6 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.754, p50 1, p95 3, max 4; per client: c0 mean 0.167 / p95 1 / max 1 (n=24), c1 mean 0.588 / p95 2 / max 2 (n=17), c2 mean 1.545 / p95 4 / max 4 (n=11), c3 mean 2.4 / p95 3 / max 3 (n=5)
- rejected updates by reason: {'stale': 2}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 107.77 ms = 1.014x (1.0x), c1 104.78 ms = 0.986x (1.0x), c2 346.64 ms = 3.262x (2.0x), c3 676.33 ms = 6.364x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 13.5 | 0.4004 | 2.1530 |
| 2 | 38.7 | 0.4720 | 2.0092 |
| 3 | 63.9 | 0.3518 | 1.8930 |
| 4 | 84.8 | 0.4072 | 1.6787 |
| 5 | 110.0 | 0.3758 | 1.6693 |
| 6 | 131.5 | 0.3944 | 1.4870 |
| 7 | 156.7 | 0.4672 | 1.4463 |
| 8 | 167.3 | 0.4766 | 1.3897 |
| 9 | 192.5 | 0.5168 | 1.3017 |
| 10 | 217.7 | 0.5260 | 1.1833 |
| 11 | 234.1 | 0.5146 | 1.1910 |
| 12 | 259.3 | 0.6074 | 1.1353 |
| 13 | 284.5 | 0.5990 | 1.1366 |
| 14 | 309.7 | 0.6304 | 1.0650 |
| 15 | 329.9 | 0.6524 | 0.9719 |
| 16 | 345.7 | 0.6354 | 0.9441 |
| 17 | 370.9 | 0.6758 | 0.9043 |
| 18 | 396.1 | 0.6950 | 0.8723 |
| 19 | 421.3 | 0.6832 | 0.8768 |
| 20 | 446.4 | 0.6776 | 0.8677 |
| 21 | 471.6 | 0.6814 | 0.8451 |
| 22 | 496.7 | 0.6834 | 0.8188 |
| 23 | 504.6 | 0.7058 | 0.7935 |
| 24 | 515.6 | 0.7114 | 0.7981 |
| 25 | 540.0 | 0.6814 | 0.8184 |
| 26 | 565.1 | 0.6648 | 0.8601 |
| 27 | 578.8 | 0.6968 | 0.8305 |
| 28 | 590.4 | 0.7158 | 0.7599 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 24 | 3.33 | 0.01 | 2.69 | 3.77 | 10.34 | 10.94 |
| c1 | 17 | 8.43 | 0.01 | 2.62 | 8.18 | 20.61 | 8.53 |
| c2 | 11 | 14.57 | 0.00 | 8.67 | 14.10 | 40.88 | 2.90 |
| c3 | 5 | 21.24 | 0.01 | 16.91 | 24.85 | 64.25 | 0.14 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 108 | 78.85 |
| c1 | 1.0 | 0.97 | 105 | 79.09 |
| c2 | 2.0 | 3.22 | 347 | 158.56 |
| c3 | 4.0 | 6.28 | 676 | 327.11 |

Round time: {'median': 25.157, 'min': 7.831, 'max': 25.233}; aggregation: {'median': 0.0801, 'total': 2.546}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3584, 'max': 0.6348}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.60 | 0.60 | True | good |
| 1 | c1 | link | 0.0 | 0.63 | 0.63 | True | good |
| 2 | c2 | link | 0.0 | 0.59 | 0.59 | True | good |
| 3 | c3 | link | 0.0 | 0.39 | 0.39 | True | good |
| 4 | c0 | link | 10.0 | 10.42 | 0.42 | True | bad |
| 5 | c0 | link | 20.0 | 20.26 | 0.26 | True | good |
| 6 | c0 | link | 50.0 | 50.29 | 0.29 | True | bad |
| 7 | c1 | link | 70.0 | 70.23 | 0.23 | True | bad |
| 8 | c3 | link | 70.0 | 70.23 | 0.23 | True | bad |
| 9 | c1 | link | 80.0 | 80.41 | 0.41 | True | good |
| 10 | c2 | link | 80.0 | 80.44 | 0.44 | True | bad |
| 11 | c1 | link | 90.0 | 90.28 | 0.28 | True | bad |
| 12 | c0 | link | 110.0 | 110.42 | 0.42 | True | good |
| 13 | c0 | link | 130.0 | 130.43 | 0.43 | True | bad |
| 14 | c2 | link | 130.0 | 130.43 | 0.43 | True | good |
| 15 | c3 | link | 140.0 | 140.40 | 0.40 | True | good |
| 16 | c1 | link | 150.0 | 150.44 | 0.44 | True | good |
| 17 | c1 | pause | 150.0 | 150.63 | 0.63 |  |  |
| 18 | c1 | unpause | 180.0 | 180.08 | 0.08 |  |  |
| 19 | c1 | link | 190.0 | 190.39 | 0.39 | True | bad |
| 20 | c2 | link | 200.0 | 200.42 | 0.42 | True | bad |
| 21 | c1 | link | 240.0 | 240.40 | 0.40 | True | good |
| 22 | c0 | link | 250.0 | 250.42 | 0.42 | True | good |
| 23 | c1 | link | 250.0 | 250.42 | 0.42 | True | bad |
| 24 | c2 | link | 250.0 | 250.43 | 0.43 | True | good |
| 25 | c1 | link | 260.0 | 260.23 | 0.23 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.22 | 0.22 | True |  |
| 27 | c2 | link | 290.0 | 290.34 | 0.34 | True | bad |
| 28 | c1 | link | 300.0 | 300.42 | 0.42 | True | bad |
| 29 | c2 | link | 300.0 | 300.41 | 0.41 | True | good |
| 30 | c1 | link | 310.0 | 310.28 | 0.28 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.34 | 0.34 | True |  |
| 32 | c3 | link | 330.0 | 330.34 | 0.34 | True | bad |
| 33 | c1 | link | 350.0 | 350.36 | 0.36 | True | bad |
| 34 | c3 | pause | 420.0 | 420.17 | 0.17 |  |  |
| 35 | c2 | link | 430.0 | 430.46 | 0.46 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.22 | 0.22 | True | good |
| 38 | c3 | unpause | 450.0 | 450.29 | 0.29 | True |  |
| 39 | c1 | link | 460.0 | 460.36 | 0.36 | True | bad |
| 40 | c2 | link | 460.0 | 460.35 | 0.35 | True | good |
| 41 | c1 | link | 500.0 | 500.15 | 0.15 | True | good |
| 42 | c0 | link | 520.0 | 520.16 | 0.16 | True | bad |
| 43 | c1 | link | 540.0 | 540.36 | 0.36 | True | bad |
| 44 | c2 | link | 540.0 | 540.36 | 0.36 | True | bad |
| 45 | c2 | link | 550.0 | 550.35 | 0.35 | True | good |
| 46 | c1 | link | 560.0 | 560.15 | 0.15 | True | good |
| 47 | c2 | link | 570.0 | 570.32 | 0.32 | True | bad |
| 48 | c1 | link | 580.0 | 580.16 | 0.16 | True | bad |
| 49 | c2 | link | 580.0 | 580.17 | 0.17 | True | good |
| 50 | c3 | link | 590.0 | 590.34 | 0.34 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 63, 'accepted': 57, 'commits': 28, 'leaves': 4, 'cancelled': 4, 'rejoins': 3, 'accepted_resend': 2, 'rejected_stale': 2, 'eval_skipped': 1}
- traffic: sent 412.6 MB, received 392.6 MB
- peak memory (MB): clients {'c0': 370.4, 'c1': 355.2}, server 603.2
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 2.683 cores, max 5.138; top RDD Process 1.425, firefox-bin 0.369, Isolated Web Co 0.335, cinnamon 0.16, claude-desktop 0.138

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
