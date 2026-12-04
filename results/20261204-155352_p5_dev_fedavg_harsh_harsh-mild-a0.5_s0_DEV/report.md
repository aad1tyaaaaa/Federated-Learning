# Run 20261204-155352_p5_dev_fedavg_harsh_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 10; wall clock: 601.0 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 60.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.201 | 94.65/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.223 | 46.82/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.246 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.247 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.5056 over a 600.0 s budget; final accuracy 0.7040
- time to target 0.7: 591.4 s
- accepted updates per client: {'0': 10, '1': 9, '2': 7, '3': 2}
- traffic: down 266.2 MB (method extras 0.0), up 246.2 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=10), c1 mean 0.0 / p95 0 / max 0 (n=9), c2 mean 0.0 / p95 0 / max 0 (n=7), c3 mean 0.0 / p95 0 / max 0 (n=2)
- rejected updates by reason: {'late': 7, 'stale': 2}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 73.06 ms = 1.004x (1.0x), c1 72.54 ms = 0.996x (1.0x), c2 302.98 ms = 4.162x (2.0x), c3 601.32 ms = 8.26x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 60.5 | 0.2656 | 2.0218 |
| 2 | 120.9 | 0.4120 | 1.5326 |
| 3 | 181.4 | 0.3796 | 1.8847 |
| 4 | 241.7 | 0.5928 | 1.1177 |
| 5 | 302.1 | 0.6106 | 1.0591 |
| 6 | 362.6 | 0.6068 | 1.0374 |
| 7 | 423.0 | 0.6646 | 0.9058 |
| 8 | 472.3 | 0.6778 | 0.8609 |
| 9 | 530.9 | 0.6868 | 0.7946 |
| 10 | 591.4 | 0.7040 | 0.7497 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 10 | 3.78 | 0.00 | 1.83 | 3.76 | 9.47 | 47.48 |
| c1 | 9 | 7.10 | 0.00 | 1.81 | 10.65 | 22.11 | 38.35 |
| c2 | 7 | 14.47 | 0.00 | 7.57 | 15.41 | 42.29 | 18.18 |
| c3 | 2 | 16.60 | 2.28 | 15.03 | 25.46 | 59.38 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 73 | 78.85 |
| c1 | 1.0 | 0.99 | 73 | 79.09 |
| c2 | 2.0 | 4.15 | 303 | 158.56 |
| c3 | 4.0 | 8.23 | 601 | 327.11 |

Round time: {'median': 60.405, 'min': 49.202, 'max': 60.416}; aggregation: {'median': 0.0512, 'total': 0.561}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3421, 'max': 0.4693}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.30 | 0.30 | True | good |
| 1 | c1 | link | 0.0 | 0.33 | 0.33 | True | good |
| 2 | c2 | link | 0.0 | 0.31 | 0.31 | True | good |
| 3 | c3 | link | 0.0 | 0.29 | 0.29 | True | good |
| 4 | c0 | link | 10.0 | 10.36 | 0.36 | True | bad |
| 5 | c0 | link | 20.0 | 20.36 | 0.36 | True | good |
| 6 | c0 | link | 50.0 | 50.34 | 0.34 | True | bad |
| 7 | c1 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 8 | c3 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 9 | c1 | link | 80.0 | 80.36 | 0.36 | True | good |
| 10 | c2 | link | 80.0 | 80.37 | 0.37 | True | bad |
| 11 | c1 | link | 90.0 | 90.34 | 0.34 | True | bad |
| 12 | c0 | link | 110.0 | 110.36 | 0.36 | True | good |
| 13 | c0 | link | 130.0 | 130.36 | 0.36 | True | bad |
| 14 | c2 | link | 130.0 | 130.34 | 0.34 | True | good |
| 15 | c3 | link | 140.0 | 140.16 | 0.16 | True | good |
| 16 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 17 | c1 | pause | 150.0 | 150.45 | 0.45 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 20 | c2 | link | 200.0 | 200.34 | 0.34 | True | bad |
| 21 | c1 | link | 240.0 | 240.33 | 0.33 | True | good |
| 22 | c0 | link | 250.0 | 250.18 | 0.18 | True | good |
| 23 | c1 | link | 250.0 | 250.17 | 0.17 | True | bad |
| 24 | c2 | link | 250.0 | 250.19 | 0.19 | True | good |
| 25 | c1 | link | 260.0 | 260.34 | 0.34 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.35 | 0.35 | True |  |
| 27 | c2 | link | 290.0 | 290.39 | 0.39 | True | bad |
| 28 | c1 | link | 300.0 | 300.35 | 0.35 | True | bad |
| 29 | c2 | link | 300.0 | 300.35 | 0.35 | True | good |
| 30 | c1 | link | 310.0 | 310.37 | 0.37 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.36 | 0.36 | True |  |
| 32 | c3 | link | 330.0 | 330.35 | 0.35 | True | bad |
| 33 | c1 | link | 350.0 | 350.34 | 0.34 | True | bad |
| 34 | c3 | pause | 420.0 | 420.11 | 0.11 |  |  |
| 35 | c2 | link | 430.0 | 430.35 | 0.35 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.37 | 0.37 | True | good |
| 38 | c3 | unpause | 450.0 | 450.47 | 0.47 | True |  |
| 39 | c1 | link | 460.0 | 460.36 | 0.36 | True | bad |
| 40 | c2 | link | 460.0 | 460.35 | 0.35 | True | good |
| 41 | c1 | link | 500.0 | 500.36 | 0.36 | True | good |
| 42 | c0 | link | 520.0 | 520.34 | 0.34 | True | bad |
| 43 | c1 | link | 540.0 | 540.33 | 0.33 | True | bad |
| 44 | c2 | link | 540.0 | 540.35 | 0.35 | True | bad |
| 45 | c2 | link | 550.0 | 550.34 | 0.34 | True | good |
| 46 | c1 | link | 560.0 | 560.36 | 0.36 | True | good |
| 47 | c2 | link | 570.0 | 570.18 | 0.18 | True | bad |
| 48 | c1 | link | 580.0 | 580.29 | 0.29 | True | bad |
| 49 | c2 | link | 580.0 | 580.27 | 0.27 | True | good |
| 50 | c3 | link | 590.0 | 590.30 | 0.30 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 43, 'accepted': 28, 'expired': 8, 'commits': 10, 'rejected_late': 7, 'leaves': 3, 'cancelled': 3, 'rejoins': 3, 'rejected_stale': 2}
- traffic: sent 266.2 MB, received 246.2 MB
- peak memory (MB): clients {}, server 514.1
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.758 cores, max 4.846; top claude-desktop 0.329, cinnamon 0.119, Xorg 0.089, firefox-bin 0.066, WebExtensions 0.035

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
