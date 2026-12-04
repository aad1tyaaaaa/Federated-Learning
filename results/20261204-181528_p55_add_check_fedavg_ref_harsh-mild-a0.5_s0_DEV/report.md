# Run 20261204-181528_p55_add_check_fedavg_ref_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 10; wall clock: 601.0 s
- git: 530ff33d3d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 60.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.198 | 94.42/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.258 | 46.82/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.24 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.257 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.4942 over a 600.0 s budget; final accuracy 0.7028
- time to target 0.7: 586.8 s
- accepted updates per client: {'0': 10, '1': 9, '2': 8, '3': 1}
- traffic: down 272.9 MB (method extras 0.0), up 246.2 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=10), c1 mean 0.0 / p95 0 / max 0 (n=9), c2 mean 0.0 / p95 0 / max 0 (n=8), c3 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'late': 7, 'stale': 2}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 67.05 ms = 0.991x (1.0x), c1 68.28 ms = 1.009x (1.0x), c2 270.86 ms = 4.003x (2.0x), c3 501.72 ms = 7.415x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 60.5 | 0.2656 | 2.0218 |
| 2 | 120.9 | 0.3792 | 1.4740 |
| 3 | 181.4 | 0.3796 | 1.9161 |
| 4 | 241.9 | 0.5186 | 1.2005 |
| 5 | 302.4 | 0.6130 | 1.0734 |
| 6 | 362.8 | 0.6092 | 1.0422 |
| 7 | 423.3 | 0.6536 | 0.9083 |
| 8 | 471.0 | 0.6738 | 0.8688 |
| 9 | 526.4 | 0.6878 | 0.7912 |
| 10 | 586.8 | 0.7028 | 0.7504 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 10 | 3.86 | 0.00 | 1.68 | 3.52 | 9.04 | 46.65 |
| c1 | 9 | 6.78 | 0.00 | 1.71 | 11.56 | 21.74 | 38.80 |
| c2 | 8 | 12.15 | 0.00 | 6.77 | 13.79 | 31.94 | 28.52 |
| c3 | 1 | 14.23 | 0.00 | 12.54 | 28.57 | 55.36 | 0.05 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.98 | 67 | 78.85 |
| c1 | 1.0 | 1.00 | 68 | 79.09 |
| c2 | 2.0 | 3.97 | 271 | 158.56 |
| c3 | 4.0 | 7.35 | 502 | 327.11 |

Round time: {'median': 60.405, 'min': 47.65, 'max': 60.423}; aggregation: {'median': 0.0387, 'total': 0.501}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3193, 'max': 0.4415}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.36 | 0.36 | True | good |
| 1 | c1 | link | 0.0 | 0.39 | 0.39 | True | good |
| 2 | c2 | link | 0.0 | 0.39 | 0.39 | True | good |
| 3 | c3 | link | 0.0 | 0.39 | 0.39 | True | good |
| 4 | c0 | link | 10.0 | 10.32 | 0.32 | True | bad |
| 5 | c0 | link | 20.0 | 20.34 | 0.34 | True | good |
| 6 | c0 | link | 50.0 | 50.31 | 0.31 | True | bad |
| 7 | c1 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 8 | c3 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 9 | c1 | link | 80.0 | 80.32 | 0.32 | True | good |
| 10 | c2 | link | 80.0 | 80.33 | 0.33 | True | bad |
| 11 | c1 | link | 90.0 | 90.30 | 0.30 | True | bad |
| 12 | c0 | link | 110.0 | 110.31 | 0.31 | True | good |
| 13 | c0 | link | 130.0 | 130.27 | 0.27 | True | bad |
| 14 | c2 | link | 130.0 | 130.27 | 0.27 | True | good |
| 15 | c3 | link | 140.0 | 140.14 | 0.14 | True | good |
| 16 | c1 | link | 150.0 | 150.32 | 0.32 | True | good |
| 17 | c1 | pause | 150.0 | 150.43 | 0.43 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.34 | 0.34 | True | bad |
| 20 | c2 | link | 200.0 | 200.36 | 0.36 | True | bad |
| 21 | c1 | link | 240.0 | 240.24 | 0.24 | True | good |
| 22 | c0 | link | 250.0 | 250.17 | 0.17 | True | good |
| 23 | c1 | link | 250.0 | 250.15 | 0.15 | True | bad |
| 24 | c2 | link | 250.0 | 250.16 | 0.16 | True | good |
| 25 | c1 | link | 260.0 | 260.22 | 0.22 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.15 | 0.15 | True |  |
| 27 | c2 | link | 290.0 | 290.15 | 0.15 | True | bad |
| 28 | c1 | link | 300.0 | 300.36 | 0.36 | True | bad |
| 29 | c2 | link | 300.0 | 300.36 | 0.36 | True | good |
| 30 | c1 | link | 310.0 | 310.34 | 0.34 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.34 | 0.34 | True |  |
| 32 | c3 | link | 330.0 | 330.34 | 0.34 | True | bad |
| 33 | c1 | link | 350.0 | 350.36 | 0.36 | True | bad |
| 34 | c3 | pause | 420.0 | 420.10 | 0.10 |  |  |
| 35 | c2 | link | 430.0 | 430.32 | 0.32 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.35 | 0.35 | True | good |
| 38 | c3 | unpause | 450.0 | 450.44 | 0.44 | True |  |
| 39 | c1 | link | 460.0 | 460.32 | 0.32 | True | bad |
| 40 | c2 | link | 460.0 | 460.34 | 0.34 | True | good |
| 41 | c1 | link | 500.0 | 500.31 | 0.31 | True | good |
| 42 | c0 | link | 520.0 | 520.32 | 0.32 | True | bad |
| 43 | c1 | link | 540.0 | 540.31 | 0.31 | True | bad |
| 44 | c2 | link | 540.0 | 540.33 | 0.33 | True | bad |
| 45 | c2 | link | 550.0 | 550.31 | 0.31 | True | good |
| 46 | c1 | link | 560.0 | 560.31 | 0.31 | True | good |
| 47 | c2 | link | 570.0 | 570.30 | 0.30 | True | bad |
| 48 | c1 | link | 580.0 | 580.33 | 0.33 | True | bad |
| 49 | c2 | link | 580.0 | 580.32 | 0.32 | True | good |
| 50 | c3 | link | 590.0 | 590.32 | 0.32 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 43, 'accepted': 28, 'expired': 8, 'commits': 10, 'rejected_late': 7, 'leaves': 5, 'cancelled': 3, 'rejoins': 3, 'rejected_stale': 2}
- traffic: sent 272.9 MB, received 246.2 MB
- peak memory (MB): clients {'c0': 317.1, 'c2': 314.4}, server 528.7
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.688 cores, max 2.289; top Isolated Web Co 0.272, firefox-bin 0.171, claude-desktop 0.065, cinnamon 0.06, Xorg 0.034

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
