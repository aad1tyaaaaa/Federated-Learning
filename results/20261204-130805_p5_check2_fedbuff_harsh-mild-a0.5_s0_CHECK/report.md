# Run 20261204-130805_p5_check2_fedbuff_harsh-mild-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 13; wall clock: 211.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.2 | 94.68/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.223 | 46.5/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.213 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.214 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.4997 over a 210.0 s budget; final accuracy 0.6186
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 13, '1': 9, '2': 3, '3': 2}
- traffic: down 206.3 MB (method extras 0.0), up 179.7 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.111, p50 1, p95 3, max 5; per client: c0 mean 0.692 / p95 1 / max 1 (n=13), c1 mean 0.889 / p95 2 / max 2 (n=9), c2 mean 1.667 / p95 2 / max 2 (n=3), c3 mean 4.0 / p95 5 / max 5 (n=2)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.91 ms = 1.004x (1.0x), c1 72.29 ms = 0.996x (1.0x), c2 233.27 ms = 3.213x (2.0x), c3 777.58 ms = 10.71x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 10.5 | 0.4134 | 1.9418 |
| 2 | 24.7 | 0.3890 | 1.7410 |
| 3 | 35.3 | 0.3134 | 2.4354 |
| 4 | 38.9 | 0.3498 | 2.0260 |
| 5 | 51.0 | 0.4608 | 1.4601 |
| 6 | 57.7 | 0.5398 | 1.3811 |
| 7 | 80.0 | 0.5890 | 1.1043 |
| 8 | 105.4 | 0.5868 | 1.0727 |
| 9 | 116.5 | 0.5950 | 1.0942 |
| 10 | 139.5 | 0.5146 | 1.3277 |
| 11 | 167.9 | 0.4684 | 1.5514 |
| 12 | 187.0 | 0.5780 | 1.1261 |
| 13 | 192.3 | 0.6186 | 1.0384 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 13 | 3.44 | 0.00 | 1.82 | 7.27 | 11.89 | 0.03 |
| c1 | 9 | 6.82 | 0.00 | 1.81 | 5.93 | 14.81 | 0.05 |
| c2 | 3 | 12.21 | 0.00 | 5.83 | 15.18 | 35.21 | 0.05 |
| c3 | 2 | 21.70 | 0.00 | 19.44 | 20.27 | 61.41 | 0.04 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 73 | 78.85 |
| c1 | 1.0 | 0.99 | 72 | 79.09 |
| c2 | 2.0 | 3.20 | 233 | 158.56 |
| c3 | 4.0 | 10.66 | 778 | 327.11 |

Round time: None; aggregation: {'median': 0.0243, 'total': 0.32}

## Timeline: planned vs applied

27 events (sha bafcb3849cf87457); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3315, 'max': 0.5291}; late []; failed []; readback mismatches []; skipped (run ended) 2

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.39 | 0.39 | True | good |
| 1 | c1 | link | 0.0 | 0.41 | 0.41 | True | good |
| 2 | c2 | link | 0.0 | 0.40 | 0.40 | True | good |
| 3 | c3 | link | 0.0 | 0.40 | 0.40 | True | good |
| 4 | c0 | link | 10.0 | 10.29 | 0.29 | True | bad |
| 5 | c0 | link | 20.0 | 20.33 | 0.33 | True | good |
| 6 | c2 | blackhole_on | 40.0 | 40.16 | 0.16 | True |  |
| 7 | c0 | link | 50.0 | 50.32 | 0.32 | True | bad |
| 8 | c1 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 9 | c3 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 10 | c1 | link | 80.0 | 80.37 | 0.37 | True | good |
| 11 | c2 | blackhole_off | 80.0 | 80.36 | 0.36 | True |  |
| 12 | c2 | link | 80.0 | 80.53 | 0.53 | True | bad |
| 13 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 14 | c3 | pause | 95.0 | 95.10 | 0.10 |  |  |
| 15 | c0 | link | 110.0 | 110.31 | 0.31 | True | good |
| 16 | c3 | unpause | 125.0 | 125.11 | 0.11 |  |  |
| 17 | c0 | link | 130.0 | 130.15 | 0.15 | True | bad |
| 18 | c2 | link | 130.0 | 130.18 | 0.18 | True | good |
| 19 | c3 | link | 140.0 | 140.15 | 0.15 | True | good |
| 20 | c1 | link | 150.0 | 150.34 | 0.34 | True | good |
| 21 | c1 | pause | 150.0 | 150.45 | 0.45 |  |  |
| 22 | c1 | unpause | 180.0 | 180.05 | 0.05 |  |  |
| 23 | c1 | link | 190.0 | 190.19 | 0.19 | True | bad |
| 24 | c2 | link | 200.0 | 200.15 | 0.15 | True | bad |
| 25 | c2 | blackhole_off | 310.0 |  |  |  | run ended |
| 26 | c3 | unpause | 450.0 |  |  |  | run ended |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 33, 'accepted': 27, 'commits': 13, 'eval_skipped': 3, 'leaves': 3, 'cancelled': 3, 'rejoins': 3, 'accepted_resend': 1}
- traffic: sent 206.3 MB, received 179.7 MB
- peak memory (MB): clients {'c0': 315.3, 'c2': 314.9}, server 538.2
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.461 cores, max 1.033; top claude-desktop 0.225, cinnamon 0.087, Xorg 0.071, claude 0.028, mintreport-tray 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
