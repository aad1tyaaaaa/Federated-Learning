# Run 20261204-185527_p55_add_dev_add_th6.0_eps0.5_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 26; wall clock: 601.0 s
- git: 530ff33d3d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.193 | 94.72/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.235 | 46.83/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.228 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.207 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.5261 over a 600.0 s budget; final accuracy 0.6830
- time to target 0.7: 368.3 s
- accepted updates per client: {'0': 26, '1': 9, '2': 1}
- traffic: down 395.7 MB (method extras 0.0), up 382.4 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=26), c1 mean 0.0 / p95 0 / max 0 (n=9), c2 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'late': 20}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 80.38 ms = 1.082x (1.0x), c1 68.21 ms = 0.918x (1.0x), c2 154.11 ms = 2.074x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 21.8 | 0.3058 | 1.9433 |
| 2 | 32.8 | 0.2562 | 2.3931 |
| 3 | 41.0 | 0.3436 | 2.4687 |
| 4 | 72.0 | 0.5596 | 1.4344 |
| 5 | 141.1 | 0.4174 | 1.7136 |
| 6 | 216.2 | 0.4390 | 1.6913 |
| 7 | 253.2 | 0.3486 | 2.4825 |
| 8 | 275.1 | 0.5720 | 1.1327 |
| 9 | 287.6 | 0.6456 | 1.0516 |
| 10 | 308.5 | 0.6528 | 0.9928 |
| 11 | 326.3 | 0.6618 | 0.9906 |
| 12 | 340.7 | 0.6766 | 0.8713 |
| 13 | 368.3 | 0.7088 | 0.7511 |
| 14 | 397.5 | 0.5256 | 1.2990 |
| 15 | 405.0 | 0.5082 | 1.3385 |
| 16 | 412.4 | 0.5300 | 1.3724 |
| 17 | 442.7 | 0.5568 | 1.4490 |
| 18 | 450.1 | 0.5922 | 1.1842 |
| 19 | 459.1 | 0.5346 | 1.4153 |
| 20 | 467.7 | 0.6184 | 1.2051 |
| 21 | 476.5 | 0.5760 | 1.3005 |
| 22 | 484.9 | 0.5340 | 1.5089 |
| 23 | 492.3 | 0.5868 | 1.4316 |
| 24 | 501.1 | 0.5874 | 1.3563 |
| 25 | 509.4 | 0.6024 | 1.2674 |
| 26 | 547.2 | 0.6830 | 0.8654 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 26 | 3.04 | 0.00 | 2.01 | 3.35 | 8.62 | 2.88 |
| c1 | 9 | 6.73 | 0.00 | 1.71 | 6.70 | 16.50 | 0.05 |
| c2 | 1 | 12.68 | 0.01 | 3.85 | 11.03 | 27.57 | 0.04 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 80 | 78.85 |
| c1 | 1.0 | 0.85 | 68 | 79.09 |
| c2 | 2.0 | 1.92 | 154 | 158.56 |

Round time: {'median': 13.372, 'min': 7.336, 'max': 37.718}; aggregation: {'median': 0.0181, 'total': 0.622}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3232, 'max': 0.9432}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.35 | 0.35 | True | good |
| 1 | c1 | link | 0.0 | 0.41 | 0.41 | True | good |
| 2 | c2 | link | 0.0 | 0.40 | 0.40 | True | good |
| 3 | c3 | link | 0.0 | 0.38 | 0.38 | True | good |
| 4 | c0 | link | 10.0 | 10.21 | 0.21 | True | bad |
| 5 | c0 | link | 20.0 | 20.58 | 0.58 | True | good |
| 6 | c0 | link | 50.0 | 50.36 | 0.36 | True | bad |
| 7 | c1 | link | 70.0 | 70.24 | 0.24 | True | bad |
| 8 | c3 | link | 70.0 | 70.18 | 0.18 | True | bad |
| 9 | c1 | link | 80.0 | 80.15 | 0.15 | True | good |
| 10 | c2 | link | 80.0 | 80.15 | 0.15 | True | bad |
| 11 | c1 | link | 90.0 | 90.16 | 0.16 | True | bad |
| 12 | c0 | link | 110.0 | 110.35 | 0.35 | True | good |
| 13 | c0 | link | 130.0 | 130.31 | 0.31 | True | bad |
| 14 | c2 | link | 130.0 | 130.29 | 0.29 | True | good |
| 15 | c3 | link | 140.0 | 140.32 | 0.32 | True | good |
| 16 | c1 | link | 150.0 | 150.32 | 0.32 | True | good |
| 17 | c1 | pause | 150.0 | 150.47 | 0.47 |  |  |
| 18 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 19 | c1 | link | 190.0 | 190.35 | 0.35 | True | bad |
| 20 | c2 | link | 200.0 | 200.37 | 0.37 | True | bad |
| 21 | c1 | link | 240.0 | 240.34 | 0.34 | True | good |
| 22 | c0 | link | 250.0 | 250.46 | 0.46 | True | good |
| 23 | c1 | link | 250.0 | 250.46 | 0.46 | True | bad |
| 24 | c2 | link | 250.0 | 250.45 | 0.45 | True | good |
| 25 | c1 | link | 260.0 | 260.23 | 0.23 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.13 | 0.13 | True |  |
| 27 | c2 | link | 290.0 | 290.16 | 0.16 | True | bad |
| 28 | c1 | link | 300.0 | 300.32 | 0.32 | True | bad |
| 29 | c2 | link | 300.0 | 300.33 | 0.33 | True | good |
| 30 | c1 | link | 310.0 | 310.21 | 0.21 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.21 | 0.21 | True |  |
| 32 | c3 | link | 330.0 | 330.17 | 0.17 | True | bad |
| 33 | c1 | link | 350.0 | 350.24 | 0.24 | True | bad |
| 34 | c3 | pause | 420.0 | 420.94 | 0.94 |  |  |
| 35 | c2 | link | 430.0 | 430.33 | 0.33 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.34 | 0.34 | True | good |
| 38 | c3 | unpause | 450.0 | 450.44 | 0.44 | True |  |
| 39 | c1 | link | 460.0 | 460.26 | 0.26 | True | bad |
| 40 | c2 | link | 460.0 | 460.26 | 0.26 | True | good |
| 41 | c1 | link | 500.0 | 500.30 | 0.30 | True | good |
| 42 | c0 | link | 520.0 | 520.33 | 0.33 | True | bad |
| 43 | c1 | link | 540.0 | 540.43 | 0.43 | True | bad |
| 44 | c2 | link | 540.0 | 540.42 | 0.42 | True | bad |
| 45 | c2 | link | 550.0 | 550.13 | 0.13 | True | good |
| 46 | c1 | link | 560.0 | 560.30 | 0.30 | True | good |
| 47 | c2 | link | 570.0 | 570.33 | 0.33 | True | bad |
| 48 | c1 | link | 580.0 | 580.34 | 0.34 | True | bad |
| 49 | c2 | link | 580.0 | 580.33 | 0.33 | True | good |
| 50 | c3 | link | 590.0 | 590.31 | 0.31 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 58, 'accepted': 36, 'expired': 20, 'commits': 26, 'rejected_late': 20, 'probes_sent': 75, 'probes_answered': 74, 'eval_skipped': 11, 'rounds_skipped': 5, 'leaves': 7, 'rejoins': 3}
- traffic: sent 395.7 MB, received 382.4 MB
- peak memory (MB): clients {'c0': 348.6, 'c1': 329.9, 'c2': 324.9, 'c3': 324.3}, server 513.2
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 1.309 cores, max 5.505; top firefox-bin 0.48, Isolated Web Co 0.359, claude-desktop 0.115, cinnamon 0.091, WebExtensions 0.064

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
