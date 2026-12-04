# Run 20261204-182707_p55_add_check_add_th1.5_eps0.5_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 36; wall clock: 601.0 s
- git: 530ff33d3d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.216 | 94.69/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.232 | 46.5/46.83 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.223 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.253 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.4863 over a 600.0 s budget; final accuracy 0.5976
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 34, '1': 3}
- traffic: down 396.4 MB (method extras 0.0), up 402.8 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=34), c1 mean 0.0 / p95 0 / max 0 (n=3)
- rejected updates by reason: {'late': 19}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 90.76 ms = 1.169x (1.0x), c1 64.46 ms = 0.831x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.1 | 0.3022 | 2.8253 |
| 2 | 32.6 | 0.3044 | 2.8188 |
| 3 | 45.0 | 0.3782 | 2.7026 |
| 4 | 66.9 | 0.4130 | 1.8009 |
| 5 | 132.8 | 0.4078 | 1.8003 |
| 6 | 208.8 | 0.3472 | 2.4006 |
| 7 | 260.4 | 0.5794 | 1.4652 |
| 8 | 269.2 | 0.4420 | 1.4612 |
| 9 | 285.2 | 0.6496 | 0.9982 |
| 10 | 293.2 | 0.5074 | 1.3438 |
| 11 | 301.1 | 0.4874 | 1.5433 |
| 12 | 309.8 | 0.4690 | 1.4395 |
| 13 | 318.1 | 0.5114 | 1.4302 |
| 14 | 326.7 | 0.4836 | 1.4954 |
| 15 | 335.0 | 0.5188 | 1.4866 |
| 16 | 343.8 | 0.5430 | 1.5405 |
| 17 | 352.3 | 0.5740 | 1.2878 |
| 18 | 360.9 | 0.5178 | 1.5058 |
| 19 | 369.5 | 0.6024 | 1.2722 |
| 20 | 379.3 | 0.5524 | 1.3789 |
| 21 | 388.0 | 0.5174 | 1.5778 |
| 22 | 397.1 | 0.5758 | 1.4759 |
| 23 | 405.5 | 0.5790 | 1.3918 |
| 24 | 415.1 | 0.5986 | 1.3110 |
| 25 | 425.0 | 0.5804 | 1.4390 |
| 26 | 433.1 | 0.6080 | 1.3064 |
| 27 | 441.2 | 0.6132 | 1.2418 |
| 28 | 450.7 | 0.6524 | 1.1449 |
| 29 | 459.6 | 0.6352 | 1.2522 |
| 30 | 467.6 | 0.6244 | 1.1918 |
| 31 | 476.6 | 0.6096 | 1.3627 |
| 32 | 485.1 | 0.6288 | 1.3752 |
| 33 | 493.8 | 0.5900 | 1.4228 |
| 34 | 501.8 | 0.6334 | 1.2441 |
| 35 | 510.7 | 0.5980 | 1.3201 |
| 36 | 519.3 | 0.5976 | 1.4222 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 34 | 3.06 | 0.00 | 2.27 | 3.22 | 8.60 | 0.03 |
| c1 | 3 | 6.33 | 0.00 | 1.61 | 7.92 | 15.87 | 8.84 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 91 | 78.85 |
| c1 | 1.0 | 0.71 | 64 | 79.09 |

Round time: {'median': 8.655, 'min': 6.124, 'max': 27.43}; aggregation: {'median': 0.0205, 'total': 0.817}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3268, 'max': 0.4022}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.33 | 0.33 | True | good |
| 1 | c1 | link | 0.0 | 0.34 | 0.34 | True | good |
| 2 | c2 | link | 0.0 | 0.36 | 0.36 | True | good |
| 3 | c3 | link | 0.0 | 0.36 | 0.36 | True | good |
| 4 | c0 | link | 10.0 | 10.33 | 0.33 | True | bad |
| 5 | c0 | link | 20.0 | 20.20 | 0.20 | True | good |
| 6 | c0 | link | 50.0 | 50.26 | 0.26 | True | bad |
| 7 | c1 | link | 70.0 | 70.13 | 0.13 | True | bad |
| 8 | c3 | link | 70.0 | 70.14 | 0.14 | True | bad |
| 9 | c1 | link | 80.0 | 80.33 | 0.33 | True | good |
| 10 | c2 | link | 80.0 | 80.33 | 0.33 | True | bad |
| 11 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 12 | c0 | link | 110.0 | 110.31 | 0.31 | True | good |
| 13 | c0 | link | 130.0 | 130.33 | 0.33 | True | bad |
| 14 | c2 | link | 130.0 | 130.33 | 0.33 | True | good |
| 15 | c3 | link | 140.0 | 140.31 | 0.31 | True | good |
| 16 | c1 | link | 150.0 | 150.31 | 0.31 | True | good |
| 17 | c1 | pause | 150.0 | 150.37 | 0.37 |  |  |
| 18 | c1 | unpause | 180.0 | 180.33 | 0.33 |  |  |
| 19 | c1 | link | 190.0 | 190.28 | 0.28 | True | bad |
| 20 | c2 | link | 200.0 | 200.34 | 0.34 | True | bad |
| 21 | c1 | link | 240.0 | 240.32 | 0.32 | True | good |
| 22 | c0 | link | 250.0 | 250.31 | 0.31 | True | good |
| 23 | c1 | link | 250.0 | 250.31 | 0.31 | True | bad |
| 24 | c2 | link | 250.0 | 250.32 | 0.32 | True | good |
| 25 | c1 | link | 260.0 | 260.30 | 0.30 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.34 | 0.34 | True |  |
| 27 | c2 | link | 290.0 | 290.30 | 0.30 | True | bad |
| 28 | c1 | link | 300.0 | 300.37 | 0.37 | True | bad |
| 29 | c2 | link | 300.0 | 300.34 | 0.34 | True | good |
| 30 | c1 | link | 310.0 | 310.16 | 0.16 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.16 | 0.16 | True |  |
| 32 | c3 | link | 330.0 | 330.16 | 0.16 | True | bad |
| 33 | c1 | link | 350.0 | 350.32 | 0.32 | True | bad |
| 34 | c3 | pause | 420.0 | 420.18 | 0.18 |  |  |
| 35 | c2 | link | 430.0 | 430.33 | 0.33 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.36 | 0.36 | True | good |
| 38 | c3 | unpause | 450.0 | 450.40 | 0.40 | True |  |
| 39 | c1 | link | 460.0 | 460.32 | 0.32 | True | bad |
| 40 | c2 | link | 460.0 | 460.33 | 0.33 | True | good |
| 41 | c1 | link | 500.0 | 500.13 | 0.13 | True | good |
| 42 | c0 | link | 520.0 | 520.30 | 0.30 | True | bad |
| 43 | c1 | link | 540.0 | 540.38 | 0.38 | True | bad |
| 44 | c2 | link | 540.0 | 540.37 | 0.37 | True | bad |
| 45 | c2 | link | 550.0 | 550.18 | 0.18 | True | good |
| 46 | c1 | link | 560.0 | 560.35 | 0.35 | True | good |
| 47 | c2 | link | 570.0 | 570.38 | 0.38 | True | bad |
| 48 | c1 | link | 580.0 | 580.38 | 0.38 | True | bad |
| 49 | c2 | link | 580.0 | 580.39 | 0.39 | True | good |
| 50 | c3 | link | 590.0 | 590.36 | 0.36 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 56, 'probes_sent': 233, 'probes_answered': 231, 'accepted': 37, 'expired': 18, 'commits': 36, 'eval_skipped': 29, 'rejected_late': 19, 'rounds_skipped': 13, 'leaves': 6, 'rejoins': 3}
- traffic: sent 396.4 MB, received 402.8 MB
- peak memory (MB): clients {'c0': 358.2, 'c2': 314.9, 'c3': 198.2}, server 506.5
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 1.243 cores, max 4.508; top Isolated Web Co 0.406, firefox-bin 0.346, claude-desktop 0.182, cinnamon 0.11, Xorg 0.064

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
