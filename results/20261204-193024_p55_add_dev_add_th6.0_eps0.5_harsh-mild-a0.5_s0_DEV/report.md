# Run 20261204-193024_p55_add_dev_add_th6.0_eps0.5_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 30; wall clock: 601.0 s
- git: 530ff33d3d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.202 | 94.73/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.216 | 46.82/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.243 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.244 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.5422 over a 600.0 s budget; final accuracy 0.7046
- time to target 0.7: 355.8 s
- accepted updates per client: {'0': 27, '1': 12, '2': 2}
- traffic: down 413.4 MB (method extras 0.0), up 399.9 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=27), c1 mean 0.0 / p95 0 / max 0 (n=12), c2 mean 0.0 / p95 0 / max 0 (n=2)
- rejected updates by reason: {'late': 17}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 82.35 ms = 1.054x (1.0x), c1 73.97 ms = 0.946x (1.0x), c2 301.77 ms = 3.861x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 21.8 | 0.3058 | 1.9433 |
| 2 | 30.7 | 0.4270 | 1.5454 |
| 3 | 39.6 | 0.4862 | 1.3642 |
| 4 | 48.9 | 0.5278 | 1.2842 |
| 5 | 59.5 | 0.5124 | 1.5728 |
| 6 | 67.2 | 0.4174 | 1.9416 |
| 7 | 191.5 | 0.4688 | 1.6075 |
| 8 | 217.1 | 0.5404 | 1.1832 |
| 9 | 253.1 | 0.3842 | 1.9021 |
| 10 | 274.8 | 0.6246 | 1.0936 |
| 11 | 287.7 | 0.6652 | 0.9084 |
| 12 | 309.4 | 0.6758 | 0.8600 |
| 13 | 325.0 | 0.6742 | 0.8908 |
| 14 | 355.8 | 0.7090 | 0.7134 |
| 15 | 391.8 | 0.5584 | 1.2142 |
| 16 | 400.6 | 0.5728 | 1.2449 |
| 17 | 417.8 | 0.5654 | 1.2811 |
| 18 | 425.9 | 0.5718 | 1.3133 |
| 19 | 434.9 | 0.5854 | 1.3650 |
| 20 | 442.2 | 0.6254 | 1.1236 |
| 21 | 450.8 | 0.5644 | 1.3815 |
| 22 | 460.2 | 0.6398 | 1.1731 |
| 23 | 468.5 | 0.6024 | 1.2860 |
| 24 | 477.0 | 0.5810 | 1.3872 |
| 25 | 484.3 | 0.6112 | 1.3706 |
| 26 | 492.6 | 0.6116 | 1.2993 |
| 27 | 502.0 | 0.6220 | 1.2100 |
| 28 | 509.0 | 0.6080 | 1.3773 |
| 29 | 517.8 | 0.6374 | 1.1895 |
| 30 | 554.2 | 0.7046 | 0.8044 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 27 | 3.01 | 0.00 | 2.06 | 3.26 | 8.60 | 0.05 |
| c1 | 12 | 4.94 | 0.00 | 1.85 | 4.48 | 11.05 | 0.05 |
| c2 | 2 | 10.54 | 0.00 | 7.54 | 14.43 | 32.52 | 12.84 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 82 | 78.85 |
| c1 | 1.0 | 0.90 | 74 | 79.09 |
| c2 | 2.0 | 3.66 | 302 | 158.56 |

Round time: {'median': 9.306, 'min': 7.006, 'max': 36.388}; aggregation: {'median': 0.0202, 'total': 0.801}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3362, 'max': 0.4549}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.40 | 0.40 | True | good |
| 1 | c1 | link | 0.0 | 0.37 | 0.37 | True | good |
| 2 | c2 | link | 0.0 | 0.41 | 0.41 | True | good |
| 3 | c3 | link | 0.0 | 0.40 | 0.40 | True | good |
| 4 | c0 | link | 10.0 | 10.35 | 0.35 | True | bad |
| 5 | c0 | link | 20.0 | 20.38 | 0.38 | True | good |
| 6 | c0 | link | 50.0 | 50.18 | 0.18 | True | bad |
| 7 | c1 | link | 70.0 | 70.18 | 0.18 | True | bad |
| 8 | c3 | link | 70.0 | 70.17 | 0.17 | True | bad |
| 9 | c1 | link | 80.0 | 80.34 | 0.34 | True | good |
| 10 | c2 | link | 80.0 | 80.34 | 0.34 | True | bad |
| 11 | c1 | link | 90.0 | 90.15 | 0.15 | True | bad |
| 12 | c0 | link | 110.0 | 110.32 | 0.32 | True | good |
| 13 | c0 | link | 130.0 | 130.34 | 0.34 | True | bad |
| 14 | c2 | link | 130.0 | 130.34 | 0.34 | True | good |
| 15 | c3 | link | 140.0 | 140.34 | 0.34 | True | good |
| 16 | c1 | link | 150.0 | 150.34 | 0.34 | True | good |
| 17 | c1 | pause | 150.0 | 150.45 | 0.45 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 20 | c2 | link | 200.0 | 200.36 | 0.36 | True | bad |
| 21 | c1 | link | 240.0 | 240.33 | 0.33 | True | good |
| 22 | c0 | link | 250.0 | 250.33 | 0.33 | True | good |
| 23 | c1 | link | 250.0 | 250.34 | 0.34 | True | bad |
| 24 | c2 | link | 250.0 | 250.33 | 0.33 | True | good |
| 25 | c1 | link | 260.0 | 260.33 | 0.33 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.33 | 0.33 | True |  |
| 27 | c2 | link | 290.0 | 290.15 | 0.15 | True | bad |
| 28 | c1 | link | 300.0 | 300.34 | 0.34 | True | bad |
| 29 | c2 | link | 300.0 | 300.34 | 0.34 | True | good |
| 30 | c1 | link | 310.0 | 310.15 | 0.15 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.17 | 0.17 | True |  |
| 32 | c3 | link | 330.0 | 330.28 | 0.28 | True | bad |
| 33 | c1 | link | 350.0 | 350.33 | 0.33 | True | bad |
| 34 | c3 | pause | 420.0 | 420.07 | 0.07 |  |  |
| 35 | c2 | link | 430.0 | 430.14 | 0.14 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.33 | 0.33 | True | good |
| 38 | c3 | unpause | 450.0 | 450.45 | 0.45 | True |  |
| 39 | c1 | link | 460.0 | 460.34 | 0.34 | True | bad |
| 40 | c2 | link | 460.0 | 460.36 | 0.36 | True | good |
| 41 | c1 | link | 500.0 | 500.33 | 0.33 | True | good |
| 42 | c0 | link | 520.0 | 520.15 | 0.15 | True | bad |
| 43 | c1 | link | 540.0 | 540.35 | 0.35 | True | bad |
| 44 | c2 | link | 540.0 | 540.36 | 0.36 | True | bad |
| 45 | c2 | link | 550.0 | 550.34 | 0.34 | True | good |
| 46 | c1 | link | 560.0 | 560.35 | 0.35 | True | good |
| 47 | c2 | link | 570.0 | 570.34 | 0.34 | True | bad |
| 48 | c1 | link | 580.0 | 580.34 | 0.34 | True | bad |
| 49 | c2 | link | 580.0 | 580.33 | 0.33 | True | good |
| 50 | c3 | link | 590.0 | 590.34 | 0.34 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 60, 'accepted': 41, 'expired': 18, 'commits': 30, 'eval_skipped': 17, 'rejected_late': 17, 'probes_sent': 108, 'probes_answered': 107, 'rounds_skipped': 6, 'leaves': 6, 'rejoins': 3}
- traffic: sent 413.4 MB, received 399.9 MB
- peak memory (MB): clients {'c0': 318.2, 'c1': 324.8, 'c2': 313.5, 'c3': 305.1}, server 509.0
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.486 cores, max 1.275; top claude-desktop 0.247, cinnamon 0.096, Xorg 0.08, mintreport-tray 0.016, claude 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
