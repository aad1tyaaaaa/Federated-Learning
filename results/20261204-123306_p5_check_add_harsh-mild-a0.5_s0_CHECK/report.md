# Run 20261204-123306_p5_check_add_harsh-mild-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 2; wall clock: 211.0 s
- git: 2d29834fef dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.209 | 94.46/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.206 | 46.51/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.226 | 18.26/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.237 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.2852 over a 210.0 s budget; final accuracy 0.3402
- time to target 0.7: not reached (censored)
- accepted updates per client: {'1': 2}
- traffic: down 346.0 MB (method extras 0.0), up 206.3 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c1 mean 0.0 / p95 0 / max 0 (n=2)
- rejected updates by reason: {'late': 29}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c1 70.17 ms = 1.0x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 63.6 | 0.2768 | 2.9986 |
| 2 | 70.4 | 0.3402 | 2.7967 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c1 | 2 | 1.72 | 0.01 | 1.75 | 2.14 | 5.63 | 1.09 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c1 | 1.0 | 1.00 | 70 | 79.09 |

Round time: {'median': 6.7, 'min': 6.618, 'max': 6.783}; aggregation: {'median': 0.0232, 'total': 0.046}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

27 events (sha bafcb3849cf87457); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3494, 'max': 0.7093}; late []; failed []; readback mismatches []; skipped (run ended) 2

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.36 | 0.36 | True | good |
| 1 | c1 | link | 0.0 | 0.36 | 0.36 | True | good |
| 2 | c2 | link | 0.0 | 0.33 | 0.33 | True | good |
| 3 | c3 | link | 0.0 | 0.37 | 0.37 | True | good |
| 4 | c0 | link | 10.0 | 10.40 | 0.40 | True | bad |
| 5 | c0 | link | 20.0 | 20.32 | 0.32 | True | good |
| 6 | c2 | blackhole_on | 40.0 | 40.36 | 0.36 | True |  |
| 7 | c0 | link | 50.0 | 50.31 | 0.31 | True | bad |
| 8 | c1 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 9 | c3 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 10 | c1 | link | 80.0 | 80.36 | 0.36 | True | good |
| 11 | c2 | blackhole_off | 80.0 | 80.35 | 0.35 | True |  |
| 12 | c2 | link | 80.0 | 80.71 | 0.71 | True | bad |
| 13 | c1 | link | 90.0 | 90.15 | 0.15 | True | bad |
| 14 | c3 | pause | 95.0 | 95.13 | 0.13 |  |  |
| 15 | c0 | link | 110.0 | 110.34 | 0.34 | True | good |
| 16 | c3 | unpause | 125.0 | 125.11 | 0.11 |  |  |
| 17 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 18 | c2 | link | 130.0 | 130.36 | 0.36 | True | good |
| 19 | c3 | link | 140.0 | 140.35 | 0.35 | True | good |
| 20 | c1 | link | 150.0 | 150.34 | 0.34 | True | good |
| 21 | c1 | pause | 150.0 | 150.46 | 0.46 |  |  |
| 22 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 23 | c1 | link | 190.0 | 190.30 | 0.30 | True | bad |
| 24 | c2 | link | 200.0 | 200.34 | 0.34 | True | bad |
| 25 | c2 | blackhole_off | 310.0 |  |  |  | run ended |
| 26 | c3 | unpause | 450.0 |  |  |  | run ended |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 60, 'expired': 54, 'rounds_skipped': 26, 'rejected_late': 29, 'leaves': 4, 'accepted': 2, 'commits': 2, 'eval_skipped': 1, 'rejoins': 3, 'cancelled': 1}
- traffic: sent 346.0 MB, received 206.3 MB
- peak memory (MB): clients {'c3': 188.9}, server 502.1
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.46 cores, max 0.673; top claude-desktop 0.222, cinnamon 0.091, Xorg 0.075, claude 0.022, mintreport-tray 0.016

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
