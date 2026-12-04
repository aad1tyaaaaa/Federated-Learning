# Run 20261204-121742_p5_check_fedavg_wait_harsh-mild-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 3; wall clock: 211.0 s
- git: 2d29834fef dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout none s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.199 | 94.62/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.212 | 46.83/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.22 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.239 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg_wait; accuracy-time area 0.3228 over a 210.0 s budget; final accuracy 0.3952
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 4, '1': 2, '2': 2, '3': 1}
- traffic: down 86.5 MB (method extras 0.0), up 66.6 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=4), c1 mean 0.0 / p95 0 / max 0 (n=2), c2 mean 0.0 / p95 0 / max 0 (n=2), c3 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'stale': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.08 ms = 0.756x (1.0x), c1 118.52 ms = 1.244x (1.0x), c2 498.13 ms = 5.227x (2.0x), c3 1399.44 ms = 14.685x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 65.2 | 0.3270 | 1.9621 |
| 2 | 113.9 | 0.4486 | 1.5320 |
| 3 | 171.9 | 0.3952 | 1.7514 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 4 | 6.74 | 0.01 | 1.80 | 5.94 | 14.48 | 50.25 |
| c1 | 2 | 5.65 | 0.00 | 2.96 | 5.09 | 13.71 | 43.23 |
| c2 | 2 | 16.69 | 0.00 | 12.45 | 10.86 | 40.04 | 45.91 |
| c3 | 1 | 8.96 | 0.00 | 34.99 | 21.15 | 65.11 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.61 | 72 | 78.85 |
| c1 | 1.0 | 1.00 | 119 | 79.09 |
| c2 | 2.0 | 4.20 | 498 | 158.56 |
| c3 | 4.0 | 11.81 | 1399 | 327.11 |

Round time: {'median': 58.003, 'min': 48.651, 'max': 65.122}; aggregation: {'median': 0.0317, 'total': 0.129}

## Timeline: planned vs applied

27 events (sha bafcb3849cf87457); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.344, 'max': 0.6718}; late []; failed []; readback mismatches []; skipped (run ended) 2

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.32 | 0.32 | True | good |
| 1 | c1 | link | 0.0 | 0.43 | 0.43 | True | good |
| 2 | c2 | link | 0.0 | 0.37 | 0.37 | True | good |
| 3 | c3 | link | 0.0 | 0.37 | 0.37 | True | good |
| 4 | c0 | link | 10.0 | 10.35 | 0.35 | True | bad |
| 5 | c0 | link | 20.0 | 20.36 | 0.36 | True | good |
| 6 | c2 | blackhole_on | 40.0 | 40.33 | 0.33 | True |  |
| 7 | c0 | link | 50.0 | 50.34 | 0.34 | True | bad |
| 8 | c1 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 9 | c3 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 10 | c1 | link | 80.0 | 80.35 | 0.35 | True | good |
| 11 | c2 | blackhole_off | 80.0 | 80.35 | 0.35 | True |  |
| 12 | c2 | link | 80.0 | 80.67 | 0.67 | True | bad |
| 13 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 14 | c3 | pause | 95.0 | 95.11 | 0.11 |  |  |
| 15 | c0 | link | 110.0 | 110.34 | 0.34 | True | good |
| 16 | c3 | unpause | 125.0 | 125.10 | 0.10 |  |  |
| 17 | c0 | link | 130.0 | 130.34 | 0.34 | True | bad |
| 18 | c2 | link | 130.0 | 130.33 | 0.33 | True | good |
| 19 | c3 | link | 140.0 | 140.33 | 0.33 | True | good |
| 20 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 21 | c1 | pause | 150.0 | 150.45 | 0.45 |  |  |
| 22 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 23 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 24 | c2 | link | 200.0 | 200.33 | 0.33 | True | bad |
| 25 | c2 | blackhole_off | 310.0 |  |  |  | run ended |
| 26 | c3 | unpause | 450.0 |  |  |  | run ended |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 13, 'accepted': 9, 'leaves': 6, 'commits': 3, 'rejoins': 3, 'cancelled': 2, 'rejected_stale': 1}
- traffic: sent 86.5 MB, received 66.6 MB
- peak memory (MB): clients {'c0': 313.4, 'c1': 312.3, 'c2': 314.2, 'c3': 305.0}, server 501.0
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.483 cores, max 0.617; top claude-desktop 0.229, cinnamon 0.098, Xorg 0.081, claude 0.024, mintreport-tray 0.018

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
