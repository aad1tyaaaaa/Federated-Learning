# Run 20261204-165213_p5_dev_fedavg_wait_harsh_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 8; wall clock: 601.0 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout none s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.217 | 94.59/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.237 | 46.84/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.271 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.262 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg_wait; accuracy-time area 0.4794 over a 600.0 s budget; final accuracy 0.6830
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 8, '1': 7, '2': 6, '3': 7}
- traffic: down 226.3 MB (method extras 0.0), up 193.0 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=8), c1 mean 0.0 / p95 0 / max 0 (n=7), c2 mean 0.0 / p95 0 / max 0 (n=6), c3 mean 0.0 / p95 0 / max 0 (n=7)
- rejected updates by reason: {'stale': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 70.3 ms = 0.981x (1.0x), c1 73.09 ms = 1.019x (1.0x), c2 296.44 ms = 4.135x (2.0x), c3 635.79 ms = 8.868x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 61.5 | 0.3270 | 1.9621 |
| 2 | 165.3 | 0.4444 | 1.5173 |
| 3 | 228.4 | 0.4098 | 1.6491 |
| 4 | 291.3 | 0.5540 | 1.1540 |
| 5 | 410.1 | 0.6074 | 1.0127 |
| 6 | 461.9 | 0.6484 | 0.9526 |
| 7 | 511.0 | 0.6804 | 0.8585 |
| 8 | 579.2 | 0.6830 | 0.8349 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 8 | 3.28 | 0.00 | 1.76 | 3.94 | 8.89 | 49.11 |
| c1 | 7 | 6.74 | 0.00 | 1.83 | 12.83 | 20.39 | 51.99 |
| c2 | 6 | 13.22 | 0.00 | 7.41 | 16.38 | 40.06 | 24.77 |
| c3 | 7 | 24.03 | 0.00 | 15.89 | 26.23 | 63.06 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.96 | 70 | 78.85 |
| c1 | 1.0 | 1.00 | 73 | 79.09 |
| c2 | 2.0 | 4.06 | 296 | 158.56 |
| c3 | 4.0 | 8.70 | 636 | 327.11 |

Round time: {'median': 62.947, 'min': 49.064, 'max': 118.789}; aggregation: {'median': 0.0541, 'total': 0.424}

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3341, 'max': 0.4624}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.35 | 0.35 | True | good |
| 1 | c1 | link | 0.0 | 0.36 | 0.36 | True | good |
| 2 | c2 | link | 0.0 | 0.33 | 0.33 | True | good |
| 3 | c3 | link | 0.0 | 0.37 | 0.37 | True | good |
| 4 | c0 | link | 10.0 | 10.31 | 0.31 | True | bad |
| 5 | c0 | link | 20.0 | 20.30 | 0.30 | True | good |
| 6 | c0 | link | 50.0 | 50.30 | 0.30 | True | bad |
| 7 | c1 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 8 | c3 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 9 | c1 | link | 80.0 | 80.33 | 0.33 | True | good |
| 10 | c2 | link | 80.0 | 80.34 | 0.34 | True | bad |
| 11 | c1 | link | 90.0 | 90.29 | 0.29 | True | bad |
| 12 | c0 | link | 110.0 | 110.32 | 0.32 | True | good |
| 13 | c0 | link | 130.0 | 130.38 | 0.38 | True | bad |
| 14 | c2 | link | 130.0 | 130.40 | 0.40 | True | good |
| 15 | c3 | link | 140.0 | 140.38 | 0.38 | True | good |
| 16 | c1 | link | 150.0 | 150.31 | 0.31 | True | good |
| 17 | c1 | pause | 150.0 | 150.40 | 0.40 |  |  |
| 18 | c1 | unpause | 180.0 | 180.05 | 0.05 |  |  |
| 19 | c1 | link | 190.0 | 190.17 | 0.17 | True | bad |
| 20 | c2 | link | 200.0 | 200.35 | 0.35 | True | bad |
| 21 | c1 | link | 240.0 | 240.14 | 0.14 | True | good |
| 22 | c0 | link | 250.0 | 250.34 | 0.34 | True | good |
| 23 | c1 | link | 250.0 | 250.35 | 0.35 | True | bad |
| 24 | c2 | link | 250.0 | 250.35 | 0.35 | True | good |
| 25 | c1 | link | 260.0 | 260.37 | 0.37 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.33 | 0.33 | True |  |
| 27 | c2 | link | 290.0 | 290.33 | 0.33 | True | bad |
| 28 | c1 | link | 300.0 | 300.32 | 0.32 | True | bad |
| 29 | c2 | link | 300.0 | 300.31 | 0.31 | True | good |
| 30 | c1 | link | 310.0 | 310.37 | 0.37 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.36 | 0.36 | True |  |
| 32 | c3 | link | 330.0 | 330.34 | 0.34 | True | bad |
| 33 | c1 | link | 350.0 | 350.34 | 0.34 | True | bad |
| 34 | c3 | pause | 420.0 | 420.12 | 0.12 |  |  |
| 35 | c2 | link | 430.0 | 430.33 | 0.33 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.35 | 0.35 | True | good |
| 38 | c3 | unpause | 450.0 | 450.46 | 0.46 | True |  |
| 39 | c1 | link | 460.0 | 460.34 | 0.34 | True | bad |
| 40 | c2 | link | 460.0 | 460.34 | 0.34 | True | good |
| 41 | c1 | link | 500.0 | 500.34 | 0.34 | True | good |
| 42 | c0 | link | 520.0 | 520.33 | 0.33 | True | bad |
| 43 | c1 | link | 540.0 | 540.35 | 0.35 | True | bad |
| 44 | c2 | link | 540.0 | 540.34 | 0.34 | True | bad |
| 45 | c2 | link | 550.0 | 550.34 | 0.34 | True | good |
| 46 | c1 | link | 560.0 | 560.33 | 0.33 | True | good |
| 47 | c2 | link | 570.0 | 570.33 | 0.33 | True | bad |
| 48 | c1 | link | 580.0 | 580.16 | 0.16 | True | bad |
| 49 | c2 | link | 580.0 | 580.17 | 0.17 | True | good |
| 50 | c3 | link | 590.0 | 590.15 | 0.15 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 35, 'accepted': 28, 'commits': 8, 'leaves': 3, 'cancelled': 3, 'rejoins': 3, 'rejected_stale': 1}
- traffic: sent 226.3 MB, received 193.0 MB
- peak memory (MB): clients {'c0': 328.5, 'c2': 319.0}, server 535.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.527 cores, max 1.649; top claude-desktop 0.196, cinnamon 0.087, Xorg 0.068, firefox-bin 0.048, Isolated Web Co 0.034

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
