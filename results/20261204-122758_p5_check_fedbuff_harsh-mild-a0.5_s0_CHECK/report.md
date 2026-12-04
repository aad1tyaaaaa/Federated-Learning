# Run 20261204-122758_p5_check_fedbuff_harsh-mild-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 16; wall clock: 211.0 s
- git: 2d29834fef dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.182 | 94.39/94.68 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.225 | 46.52/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.238 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.235 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.5639 over a 210.0 s budget; final accuracy 0.6546
- time to target 0.7: 168.2 s
- accepted updates per client: {'0': 13, '1': 14, '2': 4, '3': 2}
- traffic: down 246.2 MB (method extras 0.0), up 226.3 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.061, p50 1, p95 4, max 6; per client: c0 mean 0.538 / p95 1 / max 1 (n=13), c1 mean 0.714 / p95 2 / max 2 (n=14), c2 mean 2.5 / p95 4 / max 4 (n=4), c3 mean 4.0 / p95 6 / max 6 (n=2)
- rejected updates by reason: {'duplicate': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 73.73 ms = 1.008x (1.0x), c1 72.51 ms = 0.992x (1.0x), c2 226.24 ms = 3.094x (2.0x), c3 745.22 ms = 10.192x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.8 | 0.4134 | 1.9418 |
| 2 | 20.7 | 0.3890 | 1.7410 |
| 3 | 29.3 | 0.4088 | 1.5111 |
| 5 | 37.9 | 0.5100 | 1.2963 |
| 6 | 46.9 | 0.5880 | 1.1563 |
| 7 | 55.6 | 0.5592 | 1.2199 |
| 8 | 62.5 | 0.5818 | 1.2018 |
| 9 | 81.7 | 0.5830 | 1.5616 |
| 10 | 90.2 | 0.6188 | 1.1560 |
| 11 | 118.2 | 0.5166 | 1.4265 |
| 12 | 126.4 | 0.6186 | 1.0795 |
| 13 | 143.1 | 0.5460 | 1.3200 |
| 14 | 168.2 | 0.7096 | 0.8055 |
| 15 | 192.0 | 0.7094 | 0.8287 |
| 16 | 205.4 | 0.6546 | 0.9064 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 13 | 3.34 | 0.00 | 1.84 | 9.20 | 14.03 | 0.05 |
| c1 | 14 | 2.83 | 0.00 | 1.81 | 3.43 | 8.09 | 0.03 |
| c2 | 4 | 13.91 | 0.00 | 5.66 | 14.87 | 35.50 | 0.03 |
| c3 | 2 | 21.57 | 0.01 | 18.63 | 20.29 | 60.52 | 0.04 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 74 | 78.85 |
| c1 | 1.0 | 0.98 | 73 | 79.09 |
| c2 | 2.0 | 3.07 | 226 | 158.56 |
| c3 | 4.0 | 10.11 | 745 | 327.11 |

Round time: None; aggregation: {'median': 0.0241, 'total': 0.374}

## Timeline: planned vs applied

27 events (sha bafcb3849cf87457); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3311, 'max': 0.6917}; late []; failed []; readback mismatches []; skipped (run ended) 2

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.32 | 0.32 | True | good |
| 1 | c1 | link | 0.0 | 0.41 | 0.41 | True | good |
| 2 | c2 | link | 0.0 | 0.35 | 0.35 | True | good |
| 3 | c3 | link | 0.0 | 0.37 | 0.37 | True | good |
| 4 | c0 | link | 10.0 | 10.20 | 0.20 | True | bad |
| 5 | c0 | link | 20.0 | 20.35 | 0.35 | True | good |
| 6 | c2 | blackhole_on | 40.0 | 40.17 | 0.17 | True |  |
| 7 | c0 | link | 50.0 | 50.17 | 0.17 | True | bad |
| 8 | c1 | link | 70.0 | 70.32 | 0.32 | True | bad |
| 9 | c3 | link | 70.0 | 70.31 | 0.31 | True | bad |
| 10 | c1 | link | 80.0 | 80.35 | 0.35 | True | good |
| 11 | c2 | blackhole_off | 80.0 | 80.35 | 0.35 | True |  |
| 12 | c2 | link | 80.0 | 80.69 | 0.69 | True | bad |
| 13 | c1 | link | 90.0 | 90.34 | 0.34 | True | bad |
| 14 | c3 | pause | 95.0 | 95.09 | 0.09 |  |  |
| 15 | c0 | link | 110.0 | 110.33 | 0.33 | True | good |
| 16 | c3 | unpause | 125.0 | 125.10 | 0.10 |  |  |
| 17 | c0 | link | 130.0 | 130.22 | 0.22 | True | bad |
| 18 | c2 | link | 130.0 | 130.19 | 0.19 | True | good |
| 19 | c3 | link | 140.0 | 140.32 | 0.32 | True | good |
| 20 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 21 | c1 | pause | 150.0 | 150.44 | 0.44 |  |  |
| 22 | c1 | unpause | 180.0 | 180.06 | 0.06 |  |  |
| 23 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 24 | c2 | link | 200.0 | 200.33 | 0.33 | True | bad |
| 25 | c2 | blackhole_off | 310.0 |  |  |  | run ended |
| 26 | c3 | unpause | 450.0 |  |  |  | run ended |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 40, 'accepted': 33, 'commits': 16, 'eval_skipped': 9, 'leaves': 3, 'cancelled': 3, 'rejoins': 3, 'rejected_duplicate': 1}
- traffic: sent 246.2 MB, received 226.3 MB
- peak memory (MB): clients {'c0': 318.0}, server 556.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.433 cores, max 0.961; top claude-desktop 0.209, cinnamon 0.084, Xorg 0.07, claude 0.021, mintreport-tray 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
