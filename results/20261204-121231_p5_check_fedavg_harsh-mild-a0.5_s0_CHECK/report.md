# Run 20261204-121231_p5_check_fedavg_harsh-mild-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 3; wall clock: 211.0 s
- git: 2d29834fef dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 60.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.229 | 94.68/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.211 | 46.84/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.235 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.239 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.3131 over a 210.0 s budget; final accuracy 0.3842
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 4, '1': 2, '2': 1}
- traffic: down 93.2 MB (method extras 0.0), up 73.2 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=4), c1 mean 0.0 / p95 0 / max 0 (n=2), c2 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'late': 3, 'stale': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 77.31 ms = 0.819x (1.0x), c1 111.55 ms = 1.181x (1.0x), c2 311.2 ms = 3.296x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 60.5 | 0.3058 | 1.9433 |
| 2 | 113.6 | 0.4270 | 1.5454 |
| 3 | 171.1 | 0.3842 | 1.8859 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 4 | 6.37 | 0.00 | 1.93 | 6.16 | 14.47 | 49.81 |
| c1 | 2 | 5.51 | 0.00 | 2.79 | 9.28 | 17.58 | 39.22 |
| c2 | 1 | 24.02 | 0.00 | 7.78 | 11.22 | 43.03 | 14.49 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.69 | 77 | 78.85 |
| c1 | 1.0 | 1.00 | 112 | 79.09 |
| c2 | 2.0 | 2.79 | 311 | 158.56 |

Round time: {'median': 57.489, 'min': 53.098, 'max': 60.408}; aggregation: {'median': 0.0416, 'total': 0.124}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

27 events (sha bafcb3849cf87457); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.332, 'max': 0.702}; late []; failed []; readback mismatches []; skipped (run ended) 2

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.23 | 0.23 | True | good |
| 1 | c1 | link | 0.0 | 0.22 | 0.22 | True | good |
| 2 | c2 | link | 0.0 | 0.25 | 0.25 | True | good |
| 3 | c3 | link | 0.0 | 0.21 | 0.21 | True | good |
| 4 | c0 | link | 10.0 | 10.38 | 0.38 | True | bad |
| 5 | c0 | link | 20.0 | 20.36 | 0.36 | True | good |
| 6 | c2 | blackhole_on | 40.0 | 40.35 | 0.35 | True |  |
| 7 | c0 | link | 50.0 | 50.33 | 0.33 | True | bad |
| 8 | c1 | link | 70.0 | 70.31 | 0.31 | True | bad |
| 9 | c3 | link | 70.0 | 70.31 | 0.31 | True | bad |
| 10 | c1 | link | 80.0 | 80.36 | 0.36 | True | good |
| 11 | c2 | blackhole_off | 80.0 | 80.36 | 0.36 | True |  |
| 12 | c2 | link | 80.0 | 80.70 | 0.70 | True | bad |
| 13 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 14 | c3 | pause | 95.0 | 95.12 | 0.12 |  |  |
| 15 | c0 | link | 110.0 | 110.19 | 0.19 | True | good |
| 16 | c3 | unpause | 125.0 | 125.11 | 0.11 |  |  |
| 17 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 18 | c2 | link | 130.0 | 130.35 | 0.35 | True | good |
| 19 | c3 | link | 140.0 | 140.35 | 0.35 | True | good |
| 20 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 21 | c1 | pause | 150.0 | 150.46 | 0.46 |  |  |
| 22 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 23 | c1 | link | 190.0 | 190.34 | 0.34 | True | bad |
| 24 | c2 | link | 200.0 | 200.36 | 0.36 | True | bad |
| 25 | c2 | blackhole_off | 310.0 |  |  |  | run ended |
| 26 | c3 | unpause | 450.0 |  |  |  | run ended |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 14, 'accepted': 7, 'expired': 2, 'commits': 3, 'leaves': 6, 'cancelled': 3, 'rejected_late': 3, 'rejoins': 3, 'rejected_stale': 1}
- traffic: sent 93.2 MB, received 73.2 MB
- peak memory (MB): clients {'c0': 351.9, 'c1': 330.5, 'c2': 324.7, 'c3': 315.5}, server 513.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.73 cores, max 1.66; top claude-desktop 0.426, cinnamon 0.106, Xorg 0.087, claude 0.058, mintreport-tray 0.019

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
