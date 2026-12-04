# Run 20261204-130256_p5_check2_safa_harsh-mild-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 9; wall clock: 211.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.18 | 94.59/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.243 | 46.82/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.214 | 18.26/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.254 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.4224 over a 210.0 s budget; final accuracy 0.4806
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 7, '1': 7, '2': 3, '3': 1}
- traffic: down 153.1 MB (method extras 0.0), up 126.4 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.611, p50 0, p95 2, max 2; per client: c0 mean 0.286 / p95 1 / max 1 (n=7), c1 mean 0.286 / p95 1 / max 1 (n=7), c2 mean 1.667 / p95 2 / max 2 (n=3), c3 mean 2.0 / p95 2 / max 2 (n=1)
- rejected updates by reason: {'stale': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.76 ms = 1.0x (1.0x), c1 72.73 ms = 1.0x (1.0x), c2 313.48 ms = 4.309x (2.0x), c3 1073.52 ms = 14.758x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.8 | 0.4004 | 2.1530 |
| 2 | 31.9 | 0.4720 | 2.0092 |
| 3 | 54.4 | 0.3226 | 1.7436 |
| 4 | 75.6 | 0.4226 | 1.6201 |
| 5 | 100.7 | 0.4090 | 1.5955 |
| 6 | 125.9 | 0.3992 | 1.5733 |
| 7 | 142.4 | 0.4826 | 1.3920 |
| 8 | 167.5 | 0.4810 | 1.3929 |
| 9 | 192.7 | 0.4806 | 1.2289 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 7 | 3.42 | 0.00 | 1.82 | 9.56 | 17.54 | 11.18 |
| c1 | 7 | 3.71 | 0.00 | 1.82 | 3.25 | 8.80 | 12.11 |
| c2 | 3 | 13.35 | 0.00 | 7.84 | 13.10 | 37.23 | 16.03 |
| c3 | 1 | 10.46 | 0.00 | 26.84 | 17.05 | 54.35 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 73 | 78.85 |
| c1 | 1.0 | 1.00 | 73 | 79.09 |
| c2 | 2.0 | 4.31 | 313 | 158.56 |
| c3 | 4.0 | 14.75 | 1074 | 327.11 |

Round time: {'median': 25.156, 'min': 6.769, 'max': 25.166}; aggregation: {'median': 0.0564, 'total': 0.528}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

27 events (sha bafcb3849cf87457); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3336, 'max': 0.6703}; late []; failed []; readback mismatches []; skipped (run ended) 2

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.42 | 0.42 | True | good |
| 1 | c1 | link | 0.0 | 0.42 | 0.42 | True | good |
| 2 | c2 | link | 0.0 | 0.42 | 0.42 | True | good |
| 3 | c3 | link | 0.0 | 0.45 | 0.45 | True | good |
| 4 | c0 | link | 10.0 | 10.21 | 0.21 | True | bad |
| 5 | c0 | link | 20.0 | 20.37 | 0.37 | True | good |
| 6 | c2 | blackhole_on | 40.0 | 40.31 | 0.31 | True |  |
| 7 | c0 | link | 50.0 | 50.31 | 0.31 | True | bad |
| 8 | c1 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 9 | c3 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 10 | c1 | link | 80.0 | 80.33 | 0.33 | True | good |
| 11 | c2 | blackhole_off | 80.0 | 80.34 | 0.34 | True |  |
| 12 | c2 | link | 80.0 | 80.67 | 0.67 | True | bad |
| 13 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 14 | c3 | pause | 95.0 | 95.12 | 0.12 |  |  |
| 15 | c0 | link | 110.0 | 110.33 | 0.33 | True | good |
| 16 | c3 | unpause | 125.0 | 125.10 | 0.10 |  |  |
| 17 | c0 | link | 130.0 | 130.15 | 0.15 | True | bad |
| 18 | c2 | link | 130.0 | 130.15 | 0.15 | True | good |
| 19 | c3 | link | 140.0 | 140.33 | 0.33 | True | good |
| 20 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 21 | c1 | pause | 150.0 | 150.45 | 0.45 |  |  |
| 22 | c1 | unpause | 180.0 | 180.09 | 0.09 |  |  |
| 23 | c1 | link | 190.0 | 190.34 | 0.34 | True | bad |
| 24 | c2 | link | 200.0 | 200.36 | 0.36 | True | bad |
| 25 | c2 | blackhole_off | 310.0 |  |  |  | run ended |
| 26 | c3 | unpause | 450.0 |  |  |  | run ended |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 24, 'accepted': 18, 'commits': 9, 'eval_skipped': 1, 'leaves': 5, 'cancelled': 3, 'rejoins': 3, 'rejected_stale': 1}
- traffic: sent 153.1 MB, received 126.4 MB
- peak memory (MB): clients {'c0': 315.6, 'c1': 317.1, 'c3': 335.3}, server 530.4
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.456 cores, max 0.584; top claude-desktop 0.221, cinnamon 0.092, Xorg 0.076, claude 0.02, mintreport-tray 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
