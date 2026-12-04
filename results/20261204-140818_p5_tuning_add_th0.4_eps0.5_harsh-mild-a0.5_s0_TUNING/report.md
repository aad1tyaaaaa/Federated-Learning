# Run 20261204-140818_p5_tuning_add_th0.4_eps0.5_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 41; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.209 | 94.68/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.243 | 46.5/46.81 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.175 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.224 | 8.78/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.5188 over a 600.0 s budget; final accuracy 0.6244
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 36, '1': 4, '2': 1}
- traffic: down 379.3 MB (method extras 0.0), up 366.0 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=36), c1 mean 0.0 / p95 0 / max 0 (n=4), c2 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'late': 14}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 76.65 ms = 1.03x (1.0x), c1 72.23 ms = 0.97x (1.0x), c2 327.21 ms = 4.396x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.2 | 0.3022 | 2.8253 |
| 2 | 19.7 | 0.3562 | 2.0131 |
| 3 | 39.2 | 0.3160 | 2.2854 |
| 4 | 65.6 | 0.5212 | 1.6584 |
| 5 | 132.0 | 0.3818 | 1.5809 |
| 6 | 185.4 | 0.5192 | 1.3811 |
| 7 | 219.5 | 0.4534 | 1.5680 |
| 8 | 254.2 | 0.3704 | 1.9857 |
| 9 | 262.1 | 0.5288 | 1.4638 |
| 10 | 271.3 | 0.4748 | 1.6118 |
| 11 | 278.9 | 0.5064 | 1.5975 |
| 12 | 288.0 | 0.4908 | 1.5265 |
| 13 | 296.7 | 0.5034 | 1.8456 |
| 14 | 304.7 | 0.4810 | 1.5775 |
| 15 | 313.1 | 0.5494 | 1.5561 |
| 16 | 322.1 | 0.5028 | 1.6337 |
| 17 | 330.2 | 0.5400 | 1.6230 |
| 18 | 338.9 | 0.5606 | 1.7120 |
| 19 | 347.3 | 0.5828 | 1.4508 |
| 20 | 355.2 | 0.5266 | 1.6535 |
| 21 | 364.5 | 0.6134 | 1.4297 |
| 22 | 372.9 | 0.5582 | 1.5651 |
| 23 | 381.4 | 0.5268 | 1.7300 |
| 24 | 389.6 | 0.5766 | 1.6667 |
| 25 | 399.3 | 0.5826 | 1.5934 |
| 26 | 407.3 | 0.5970 | 1.4936 |
| 27 | 415.5 | 0.5814 | 1.6268 |
| 28 | 423.8 | 0.6102 | 1.4604 |
| 29 | 432.0 | 0.6188 | 1.3721 |
| 30 | 440.5 | 0.6518 | 1.2571 |
| 31 | 448.8 | 0.6382 | 1.3642 |
| 32 | 457.0 | 0.6338 | 1.3327 |
| 33 | 465.3 | 0.6114 | 1.5428 |
| 34 | 473.8 | 0.6306 | 1.5258 |
| 35 | 482.5 | 0.5956 | 1.5329 |
| 36 | 491.6 | 0.6388 | 1.3926 |
| 37 | 500.2 | 0.5980 | 1.4412 |
| 38 | 508.8 | 0.5942 | 1.5480 |
| 39 | 517.3 | 0.6640 | 1.2177 |
| 40 | 546.0 | 0.6676 | 1.0156 |
| 41 | 576.0 | 0.6244 | 1.1603 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 36 | 3.15 | 0.00 | 1.92 | 3.10 | 8.47 | 0.02 |
| c1 | 4 | 4.68 | 0.00 | 1.81 | 4.87 | 13.18 | 5.16 |
| c2 | 1 | 12.70 | 0.00 | 8.18 | 12.41 | 33.30 |  |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 77 | 78.85 |
| c1 | 1.0 | 0.94 | 72 | 79.09 |
| c2 | 2.0 | 4.27 | 327 | 158.56 |

Round time: {'median': 8.497, 'min': 5.912, 'max': 33.3}; aggregation: {'median': 0.0194, 'total': 0.825}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3186, 'max': 0.4511}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.36 | 0.36 | True | good |
| 1 | c1 | link | 0.0 | 0.35 | 0.35 | True | good |
| 2 | c2 | link | 0.0 | 0.39 | 0.39 | True | good |
| 3 | c3 | link | 0.0 | 0.43 | 0.43 | True | good |
| 4 | c0 | link | 10.0 | 10.13 | 0.13 | True | bad |
| 5 | c0 | link | 20.0 | 20.26 | 0.26 | True | good |
| 6 | c0 | link | 50.0 | 50.34 | 0.34 | True | bad |
| 7 | c1 | link | 70.0 | 70.32 | 0.32 | True | bad |
| 8 | c3 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 9 | c1 | link | 80.0 | 80.35 | 0.35 | True | good |
| 10 | c2 | link | 80.0 | 80.36 | 0.36 | True | bad |
| 11 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 12 | c0 | link | 110.0 | 110.32 | 0.32 | True | good |
| 13 | c0 | link | 130.0 | 130.34 | 0.34 | True | bad |
| 14 | c2 | link | 130.0 | 130.34 | 0.34 | True | good |
| 15 | c3 | link | 140.0 | 140.33 | 0.33 | True | good |
| 16 | c1 | link | 150.0 | 150.32 | 0.32 | True | good |
| 17 | c1 | pause | 150.0 | 150.44 | 0.44 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.14 | 0.14 | True | bad |
| 20 | c2 | link | 200.0 | 200.33 | 0.33 | True | bad |
| 21 | c1 | link | 240.0 | 240.35 | 0.35 | True | good |
| 22 | c0 | link | 250.0 | 250.15 | 0.15 | True | good |
| 23 | c1 | link | 250.0 | 250.18 | 0.18 | True | bad |
| 24 | c2 | link | 250.0 | 250.15 | 0.15 | True | good |
| 25 | c1 | link | 260.0 | 260.31 | 0.31 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.33 | 0.33 | True |  |
| 27 | c2 | link | 290.0 | 290.14 | 0.14 | True | bad |
| 28 | c1 | link | 300.0 | 300.17 | 0.17 | True | bad |
| 29 | c2 | link | 300.0 | 300.20 | 0.20 | True | good |
| 30 | c1 | link | 310.0 | 310.16 | 0.16 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.20 | 0.20 | True |  |
| 32 | c3 | link | 330.0 | 330.32 | 0.32 | True | bad |
| 33 | c1 | link | 350.0 | 350.14 | 0.14 | True | bad |
| 34 | c3 | pause | 420.0 | 420.06 | 0.06 |  |  |
| 35 | c2 | link | 430.0 | 430.31 | 0.31 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.35 | 0.35 | True | good |
| 38 | c3 | unpause | 450.0 | 450.45 | 0.45 | True |  |
| 39 | c1 | link | 460.0 | 460.15 | 0.15 | True | bad |
| 40 | c2 | link | 460.0 | 460.15 | 0.15 | True | good |
| 41 | c1 | link | 500.0 | 500.30 | 0.30 | True | good |
| 42 | c0 | link | 520.0 | 520.14 | 0.14 | True | bad |
| 43 | c1 | link | 540.0 | 540.36 | 0.36 | True | bad |
| 44 | c2 | link | 540.0 | 540.34 | 0.34 | True | bad |
| 45 | c2 | link | 550.0 | 550.31 | 0.31 | True | good |
| 46 | c1 | link | 560.0 | 560.35 | 0.35 | True | good |
| 47 | c2 | link | 570.0 | 570.31 | 0.31 | True | bad |
| 48 | c1 | link | 580.0 | 580.31 | 0.31 | True | bad |
| 49 | c2 | link | 580.0 | 580.33 | 0.33 | True | good |
| 50 | c3 | link | 590.0 | 590.31 | 0.31 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 58, 'accepted': 41, 'expired': 16, 'commits': 41, 'eval_skipped': 32, 'rejected_late': 14, 'rounds_skipped': 14, 'leaves': 5, 'rejoins': 3}
- traffic: sent 379.3 MB, received 366.0 MB
- peak memory (MB): clients {'c0': 326.1, 'c2': 308.9, 'c3': 307.1}, server 495.6
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.454 cores, max 1.241; top claude-desktop 0.225, cinnamon 0.087, Xorg 0.074, claude 0.022, mintreport-tray 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
