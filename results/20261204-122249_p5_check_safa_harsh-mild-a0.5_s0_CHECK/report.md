# Run 20261204-122249_p5_check_safa_harsh-mild-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 10; wall clock: 211.0 s
- git: 2d29834fef dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.228 | 94.63/94.71 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.224 | 46.84/46.83 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.242 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.237 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.3914 over a 210.0 s budget; final accuracy 0.5438
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 7, '1': 7, '2': 3, '3': 2}
- traffic: down 153.1 MB (method extras 0.0), up 126.4 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.895, p50 1, p95 4, max 4; per client: c0 mean 0.429 / p95 1 / max 1 (n=7), c1 mean 0.429 / p95 2 / max 2 (n=7), c2 mean 1.333 / p95 2 / max 2 (n=3), c3 mean 3.5 / p95 4 / max 4 (n=2)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.77 ms = 1.007x (1.0x), c1 71.7 ms = 0.993x (1.0x), c2 319.86 ms = 4.428x (2.0x), c3 848.61 ms = 11.748x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.6 | 0.4004 | 2.1530 |
| 2 | 31.8 | 0.2542 | 1.9962 |
| 3 | 57.0 | 0.3400 | 1.8426 |
| 4 | 82.1 | 0.3934 | 1.6633 |
| 5 | 107.3 | 0.3650 | 1.6161 |
| 6 | 132.4 | 0.3748 | 1.5940 |
| 7 | 141.5 | 0.4656 | 1.4106 |
| 8 | 166.6 | 0.4824 | 1.4047 |
| 9 | 191.8 | 0.4454 | 1.3519 |
| 10 | 193.4 | 0.5438 | 1.2413 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 7 | 10.19 | 0.01 | 1.82 | 9.75 | 21.73 | 8.60 |
| c1 | 7 | 3.67 | 0.00 | 1.79 | 3.40 | 8.26 | 12.65 |
| c2 | 3 | 12.61 | 0.00 | 8.00 | 13.06 | 33.68 | 1.00 |
| c3 | 2 | 21.35 | 0.04 | 21.21 | 20.43 | 63.03 | 11.52 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 73 | 78.85 |
| c1 | 1.0 | 0.99 | 72 | 79.09 |
| c2 | 2.0 | 4.40 | 320 | 158.56 |
| c3 | 4.0 | 11.66 | 849 | 327.11 |

Round time: {'median': 25.16, 'min': 1.583, 'max': 25.171}; aggregation: {'median': 0.0589, 'total': 0.592}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

27 events (sha bafcb3849cf87457); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3436, 'max': 0.6663}; late []; failed []; readback mismatches []; skipped (run ended) 2

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.40 | 0.40 | True | good |
| 1 | c1 | link | 0.0 | 0.40 | 0.40 | True | good |
| 2 | c2 | link | 0.0 | 0.38 | 0.38 | True | good |
| 3 | c3 | link | 0.0 | 0.41 | 0.41 | True | good |
| 4 | c0 | link | 10.0 | 10.19 | 0.19 | True | bad |
| 5 | c0 | link | 20.0 | 20.34 | 0.34 | True | good |
| 6 | c2 | blackhole_on | 40.0 | 40.33 | 0.33 | True |  |
| 7 | c0 | link | 50.0 | 50.33 | 0.33 | True | bad |
| 8 | c1 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 9 | c3 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 10 | c1 | link | 80.0 | 80.35 | 0.35 | True | good |
| 11 | c2 | blackhole_off | 80.0 | 80.33 | 0.33 | True |  |
| 12 | c2 | link | 80.0 | 80.67 | 0.67 | True | bad |
| 13 | c1 | link | 90.0 | 90.35 | 0.35 | True | bad |
| 14 | c3 | pause | 95.0 | 95.05 | 0.05 |  |  |
| 15 | c0 | link | 110.0 | 110.15 | 0.15 | True | good |
| 16 | c3 | unpause | 125.0 | 125.10 | 0.10 |  |  |
| 17 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 18 | c2 | link | 130.0 | 130.37 | 0.37 | True | good |
| 19 | c3 | link | 140.0 | 140.33 | 0.33 | True | good |
| 20 | c1 | link | 150.0 | 150.34 | 0.34 | True | good |
| 21 | c1 | pause | 150.0 | 150.44 | 0.44 |  |  |
| 22 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 23 | c1 | link | 190.0 | 190.35 | 0.35 | True | bad |
| 24 | c2 | link | 200.0 | 200.34 | 0.34 | True | bad |
| 25 | c2 | blackhole_off | 310.0 |  |  |  | run ended |
| 26 | c3 | unpause | 450.0 |  |  |  | run ended |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 25, 'accepted': 19, 'commits': 10, 'eval_skipped': 3, 'leaves': 4, 'cancelled': 3, 'rejoins': 3}
- traffic: sent 153.1 MB, received 126.4 MB
- peak memory (MB): clients {'c0': 315.3, 'c1': 318.1}, server 539.6
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.451 cores, max 0.639; top claude-desktop 0.209, cinnamon 0.092, Xorg 0.076, claude 0.024, mintreport-tray 0.017

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
