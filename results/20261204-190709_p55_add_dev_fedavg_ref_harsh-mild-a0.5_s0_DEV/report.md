# Run 20261204-190709_p55_add_dev_fedavg_ref_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 10; wall clock: 601.0 s
- git: 530ff33d3d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 60.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.216 | 94.7/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.256 | 46.84/46.83 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.241 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.26 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.5062 over a 600.0 s budget; final accuracy 0.7040
- time to target 0.7: 589.8 s
- accepted updates per client: {'0': 10, '1': 9, '2': 7, '3': 2}
- traffic: down 266.2 MB (method extras 0.0), up 246.2 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=10), c1 mean 0.0 / p95 0 / max 0 (n=9), c2 mean 0.0 / p95 0 / max 0 (n=7), c3 mean 0.0 / p95 0 / max 0 (n=2)
- rejected updates by reason: {'late': 7, 'stale': 2}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.24 ms = 0.997x (1.0x), c1 72.63 ms = 1.003x (1.0x), c2 316.19 ms = 4.365x (2.0x), c3 595.63 ms = 8.223x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 60.5 | 0.2656 | 2.0218 |
| 2 | 120.9 | 0.4120 | 1.5326 |
| 3 | 181.4 | 0.3796 | 1.8847 |
| 4 | 240.6 | 0.5928 | 1.1177 |
| 5 | 301.0 | 0.6106 | 1.0591 |
| 6 | 361.5 | 0.6068 | 1.0374 |
| 7 | 421.9 | 0.6646 | 0.9058 |
| 8 | 471.1 | 0.6778 | 0.8609 |
| 9 | 529.3 | 0.6868 | 0.7946 |
| 10 | 589.8 | 0.7040 | 0.7497 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 10 | 3.58 | 0.00 | 1.81 | 3.65 | 9.02 | 47.41 |
| c1 | 9 | 6.82 | 0.00 | 1.82 | 11.81 | 22.00 | 38.46 |
| c2 | 7 | 14.68 | 0.00 | 7.91 | 13.64 | 39.26 | 21.21 |
| c3 | 2 | 17.51 | 0.61 | 14.89 | 25.40 | 58.41 | 0.28 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.99 | 72 | 78.85 |
| c1 | 1.0 | 1.00 | 73 | 79.09 |
| c2 | 2.0 | 4.35 | 316 | 158.56 |
| c3 | 4.0 | 8.20 | 596 | 327.11 |

Round time: {'median': 60.406, 'min': 49.166, 'max': 60.417}; aggregation: {'median': 0.0457, 'total': 0.551}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3392, 'max': 0.4918}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.37 | 0.37 | True | good |
| 1 | c1 | link | 0.0 | 0.36 | 0.36 | True | good |
| 2 | c2 | link | 0.0 | 0.36 | 0.36 | True | good |
| 3 | c3 | link | 0.0 | 0.39 | 0.39 | True | good |
| 4 | c0 | link | 10.0 | 10.32 | 0.32 | True | bad |
| 5 | c0 | link | 20.0 | 20.31 | 0.31 | True | good |
| 6 | c0 | link | 50.0 | 50.29 | 0.29 | True | bad |
| 7 | c1 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 8 | c3 | link | 70.0 | 70.32 | 0.32 | True | bad |
| 9 | c1 | link | 80.0 | 80.34 | 0.34 | True | good |
| 10 | c2 | link | 80.0 | 80.32 | 0.32 | True | bad |
| 11 | c1 | link | 90.0 | 90.34 | 0.34 | True | bad |
| 12 | c0 | link | 110.0 | 110.34 | 0.34 | True | good |
| 13 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 14 | c2 | link | 130.0 | 130.35 | 0.35 | True | good |
| 15 | c3 | link | 140.0 | 140.18 | 0.18 | True | good |
| 16 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 17 | c1 | pause | 150.0 | 150.45 | 0.45 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 20 | c2 | link | 200.0 | 200.34 | 0.34 | True | bad |
| 21 | c1 | link | 240.0 | 240.33 | 0.33 | True | good |
| 22 | c0 | link | 250.0 | 250.33 | 0.33 | True | good |
| 23 | c1 | link | 250.0 | 250.34 | 0.34 | True | bad |
| 24 | c2 | link | 250.0 | 250.33 | 0.33 | True | good |
| 25 | c1 | link | 260.0 | 260.33 | 0.33 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.35 | 0.35 | True |  |
| 27 | c2 | link | 290.0 | 290.33 | 0.33 | True | bad |
| 28 | c1 | link | 300.0 | 300.36 | 0.36 | True | bad |
| 29 | c2 | link | 300.0 | 300.35 | 0.35 | True | good |
| 30 | c1 | link | 310.0 | 310.35 | 0.35 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.34 | 0.34 | True |  |
| 32 | c3 | link | 330.0 | 330.34 | 0.34 | True | bad |
| 33 | c1 | link | 350.0 | 350.32 | 0.33 | True | bad |
| 34 | c3 | pause | 420.0 | 420.11 | 0.11 |  |  |
| 35 | c2 | link | 430.0 | 430.34 | 0.34 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.39 | 0.39 | True | good |
| 38 | c3 | unpause | 450.0 | 450.49 | 0.49 | True |  |
| 39 | c1 | link | 460.0 | 460.35 | 0.35 | True | bad |
| 40 | c2 | link | 460.0 | 460.35 | 0.35 | True | good |
| 41 | c1 | link | 500.0 | 500.35 | 0.35 | True | good |
| 42 | c0 | link | 520.0 | 520.34 | 0.34 | True | bad |
| 43 | c1 | link | 540.0 | 540.35 | 0.35 | True | bad |
| 44 | c2 | link | 540.0 | 540.36 | 0.36 | True | bad |
| 45 | c2 | link | 550.0 | 550.36 | 0.36 | True | good |
| 46 | c1 | link | 560.0 | 560.35 | 0.35 | True | good |
| 47 | c2 | link | 570.0 | 570.35 | 0.35 | True | bad |
| 48 | c1 | link | 580.0 | 580.34 | 0.34 | True | bad |
| 49 | c2 | link | 580.0 | 580.35 | 0.35 | True | good |
| 50 | c3 | link | 590.0 | 590.19 | 0.19 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 43, 'accepted': 28, 'expired': 8, 'commits': 10, 'rejected_late': 7, 'leaves': 4, 'cancelled': 3, 'rejoins': 3, 'rejected_stale': 2}
- traffic: sent 266.2 MB, received 246.2 MB
- peak memory (MB): clients {'c0': 366.5}, server 557.7
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.456 cores, max 1.233; top claude-desktop 0.23, cinnamon 0.085, Xorg 0.07, mintreport-tray 0.016, claude 0.013

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
