# Run 20261204-133320_p5_tuning_fedavg_ref_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 10; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 60.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.202 | 94.57/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.219 | 46.83/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.22 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.251 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.4972 over a 600.0 s budget; final accuracy 0.7032
- time to target 0.7: 590.9 s
- accepted updates per client: {'0': 10, '1': 9, '2': 7, '3': 1}
- traffic: down 266.2 MB (method extras 0.0), up 246.2 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=10), c1 mean 0.0 / p95 0 / max 0 (n=9), c2 mean 0.0 / p95 0 / max 0 (n=7), c3 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'late': 8, 'stale': 2}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 71.58 ms = 0.994x (1.0x), c1 72.42 ms = 1.006x (1.0x), c2 314.95 ms = 4.374x (2.0x), c3 576.98 ms = 8.014x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 60.5 | 0.2656 | 2.0218 |
| 2 | 120.9 | 0.4120 | 1.5326 |
| 3 | 181.3 | 0.3796 | 1.8847 |
| 4 | 241.8 | 0.5182 | 1.2193 |
| 5 | 302.3 | 0.6100 | 1.0750 |
| 6 | 362.7 | 0.6098 | 1.0452 |
| 7 | 423.1 | 0.6548 | 0.9132 |
| 8 | 471.5 | 0.6752 | 0.8712 |
| 9 | 530.5 | 0.6866 | 0.7962 |
| 10 | 590.9 | 0.7032 | 0.7535 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 10 | 3.53 | 0.00 | 1.79 | 3.52 | 9.01 | 48.10 |
| c1 | 9 | 7.10 | 0.00 | 1.81 | 13.16 | 22.23 | 38.22 |
| c2 | 7 | 14.65 | 0.00 | 7.87 | 13.29 | 39.33 | 21.13 |
| c3 | 1 | 15.28 | 0.00 | 14.43 | 29.16 | 58.87 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.99 | 72 | 78.85 |
| c1 | 1.0 | 1.00 | 72 | 79.09 |
| c2 | 2.0 | 4.35 | 315 | 158.56 |
| c3 | 4.0 | 7.97 | 577 | 327.11 |

Round time: {'median': 60.405, 'min': 48.317, 'max': 60.411}; aggregation: {'median': 0.0445, 'total': 0.451}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3405, 'max': 0.4854}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.39 | 0.39 | True | good |
| 1 | c1 | link | 0.0 | 0.35 | 0.35 | True | good |
| 2 | c2 | link | 0.0 | 0.36 | 0.36 | True | good |
| 3 | c3 | link | 0.0 | 0.36 | 0.36 | True | good |
| 4 | c0 | link | 10.0 | 10.34 | 0.34 | True | bad |
| 5 | c0 | link | 20.0 | 20.37 | 0.37 | True | good |
| 6 | c0 | link | 50.0 | 50.32 | 0.32 | True | bad |
| 7 | c1 | link | 70.0 | 70.36 | 0.36 | True | bad |
| 8 | c3 | link | 70.0 | 70.37 | 0.37 | True | bad |
| 9 | c1 | link | 80.0 | 80.37 | 0.37 | True | good |
| 10 | c2 | link | 80.0 | 80.36 | 0.36 | True | bad |
| 11 | c1 | link | 90.0 | 90.32 | 0.32 | True | bad |
| 12 | c0 | link | 110.0 | 110.34 | 0.34 | True | good |
| 13 | c0 | link | 130.0 | 130.32 | 0.32 | True | bad |
| 14 | c2 | link | 130.0 | 130.31 | 0.31 | True | good |
| 15 | c3 | link | 140.0 | 140.15 | 0.15 | True | good |
| 16 | c1 | link | 150.0 | 150.34 | 0.34 | True | good |
| 17 | c1 | pause | 150.0 | 150.46 | 0.46 |  |  |
| 18 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 19 | c1 | link | 190.0 | 190.34 | 0.34 | True | bad |
| 20 | c2 | link | 200.0 | 200.35 | 0.35 | True | bad |
| 21 | c1 | link | 240.0 | 240.33 | 0.33 | True | good |
| 22 | c0 | link | 250.0 | 250.16 | 0.16 | True | good |
| 23 | c1 | link | 250.0 | 250.15 | 0.15 | True | bad |
| 24 | c2 | link | 250.0 | 250.17 | 0.17 | True | good |
| 25 | c1 | link | 260.0 | 260.34 | 0.34 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.33 | 0.33 | True |  |
| 27 | c2 | link | 290.0 | 290.33 | 0.33 | True | bad |
| 28 | c1 | link | 300.0 | 300.35 | 0.35 | True | bad |
| 29 | c2 | link | 300.0 | 300.34 | 0.34 | True | good |
| 30 | c1 | link | 310.0 | 310.33 | 0.33 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.34 | 0.34 | True |  |
| 32 | c3 | link | 330.0 | 330.34 | 0.34 | True | bad |
| 33 | c1 | link | 350.0 | 350.33 | 0.33 | True | bad |
| 34 | c3 | pause | 420.0 | 420.10 | 0.10 |  |  |
| 35 | c2 | link | 430.0 | 430.34 | 0.34 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.36 | 0.36 | True | good |
| 38 | c3 | unpause | 450.0 | 450.49 | 0.49 | True |  |
| 39 | c1 | link | 460.0 | 460.35 | 0.35 | True | bad |
| 40 | c2 | link | 460.0 | 460.35 | 0.35 | True | good |
| 41 | c1 | link | 500.0 | 500.33 | 0.33 | True | good |
| 42 | c0 | link | 520.0 | 520.34 | 0.34 | True | bad |
| 43 | c1 | link | 540.0 | 540.35 | 0.35 | True | bad |
| 44 | c2 | link | 540.0 | 540.36 | 0.36 | True | bad |
| 45 | c2 | link | 550.0 | 550.33 | 0.33 | True | good |
| 46 | c1 | link | 560.0 | 560.34 | 0.34 | True | good |
| 47 | c2 | link | 570.0 | 570.35 | 0.35 | True | bad |
| 48 | c1 | link | 580.0 | 580.33 | 0.33 | True | bad |
| 49 | c2 | link | 580.0 | 580.35 | 0.35 | True | good |
| 50 | c3 | link | 590.0 | 590.34 | 0.34 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 43, 'accepted': 27, 'expired': 9, 'commits': 10, 'rejected_late': 8, 'leaves': 3, 'cancelled': 3, 'rejoins': 3, 'rejected_stale': 2}
- traffic: sent 266.2 MB, received 246.2 MB
- peak memory (MB): clients {}, server 518.5
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.501 cores, max 1.009; top claude-desktop 0.243, cinnamon 0.098, Xorg 0.082, claude 0.027, mintreport-tray 0.018

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
