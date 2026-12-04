# Run 20261204-191846_p55_add_dev_add_th1.5_eps0.5_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 40; wall clock: 601.0 s
- git: 530ff33d3d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.187 | 94.69/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.218 | 46.82/46.83 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.23 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.236 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.5056 over a 600.0 s budget; final accuracy 0.5858
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 37, '1': 3}
- traffic: down 422.0 MB (method extras 0.0), up 415.4 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=37), c1 mean 0.0 / p95 0 / max 0 (n=3)
- rejected updates by reason: {'late': 18}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.12 ms = 1.0x (1.0x), c1 72.14 ms = 1.0x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.2 | 0.3022 | 2.8253 |
| 2 | 31.5 | 0.3044 | 2.8188 |
| 3 | 43.1 | 0.3782 | 2.7026 |
| 4 | 50.9 | 0.4444 | 2.6111 |
| 5 | 64.5 | 0.4442 | 1.8437 |
| 6 | 132.8 | 0.4808 | 1.5636 |
| 7 | 159.3 | 0.3484 | 2.4459 |
| 8 | 180.7 | 0.4826 | 1.5661 |
| 9 | 251.7 | 0.4714 | 1.6214 |
| 10 | 260.2 | 0.4590 | 1.6225 |
| 11 | 268.8 | 0.4640 | 1.8696 |
| 12 | 276.7 | 0.4506 | 1.6516 |
| 13 | 285.9 | 0.4870 | 1.6533 |
| 14 | 294.7 | 0.4720 | 1.6924 |
| 15 | 308.2 | 0.5060 | 1.6746 |
| 16 | 316.8 | 0.5128 | 1.7430 |
| 17 | 330.3 | 0.5452 | 1.4755 |
| 18 | 338.2 | 0.4894 | 1.6811 |
| 19 | 346.1 | 0.5848 | 1.4206 |
| 20 | 353.9 | 0.5240 | 1.5457 |
| 21 | 362.4 | 0.4882 | 1.8335 |
| 22 | 370.8 | 0.5520 | 1.6621 |
| 23 | 379.8 | 0.5656 | 1.5510 |
| 24 | 388.4 | 0.5886 | 1.4648 |
| 25 | 395.5 | 0.5570 | 1.6397 |
| 26 | 404.6 | 0.5886 | 1.4855 |
| 27 | 412.5 | 0.5932 | 1.3948 |
| 28 | 419.9 | 0.6436 | 1.2729 |
| 29 | 427.7 | 0.6146 | 1.4052 |
| 30 | 435.5 | 0.6194 | 1.3132 |
| 31 | 443.4 | 0.5990 | 1.5346 |
| 32 | 451.1 | 0.6130 | 1.5655 |
| 33 | 458.7 | 0.5850 | 1.5835 |
| 34 | 467.0 | 0.6226 | 1.3963 |
| 35 | 475.5 | 0.5822 | 1.4808 |
| 36 | 483.8 | 0.5824 | 1.5995 |
| 37 | 492.4 | 0.6602 | 1.2654 |
| 38 | 500.2 | 0.6470 | 1.3021 |
| 39 | 546.8 | 0.5792 | 1.4018 |
| 40 | 575.9 | 0.5858 | 1.5276 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 37 | 3.17 | 0.00 | 1.80 | 3.02 | 8.37 | 0.03 |
| c1 | 3 | 6.21 | 0.00 | 1.80 | 6.18 | 14.21 | 11.82 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 72 | 78.85 |
| c1 | 1.0 | 1.00 | 72 | 79.09 |

Round time: {'median': 8.487, 'min': 6.136, 'max': 36.756}; aggregation: {'median': 0.0196, 'total': 0.827}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3313, 'max': 0.4427}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.41 | 0.41 | True | good |
| 1 | c1 | link | 0.0 | 0.39 | 0.39 | True | good |
| 2 | c2 | link | 0.0 | 0.42 | 0.42 | True | good |
| 3 | c3 | link | 0.0 | 0.37 | 0.37 | True | good |
| 4 | c0 | link | 10.0 | 10.31 | 0.31 | True | bad |
| 5 | c0 | link | 20.0 | 20.28 | 0.28 | True | good |
| 6 | c0 | link | 50.0 | 50.33 | 0.33 | True | bad |
| 7 | c1 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 8 | c3 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 9 | c1 | link | 80.0 | 80.34 | 0.34 | True | good |
| 10 | c2 | link | 80.0 | 80.34 | 0.34 | True | bad |
| 11 | c1 | link | 90.0 | 90.37 | 0.37 | True | bad |
| 12 | c0 | link | 110.0 | 110.34 | 0.34 | True | good |
| 13 | c0 | link | 130.0 | 130.33 | 0.33 | True | bad |
| 14 | c2 | link | 130.0 | 130.34 | 0.34 | True | good |
| 15 | c3 | link | 140.0 | 140.33 | 0.33 | True | good |
| 16 | c1 | link | 150.0 | 150.33 | 0.33 | True | good |
| 17 | c1 | pause | 150.0 | 150.44 | 0.44 |  |  |
| 18 | c1 | unpause | 180.0 | 180.10 | 0.10 |  |  |
| 19 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 20 | c2 | link | 200.0 | 200.33 | 0.33 | True | bad |
| 21 | c1 | link | 240.0 | 240.34 | 0.34 | True | good |
| 22 | c0 | link | 250.0 | 250.34 | 0.34 | True | good |
| 23 | c1 | link | 250.0 | 250.33 | 0.33 | True | bad |
| 24 | c2 | link | 250.0 | 250.34 | 0.34 | True | good |
| 25 | c1 | link | 260.0 | 260.33 | 0.33 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.33 | 0.33 | True |  |
| 27 | c2 | link | 290.0 | 290.16 | 0.16 | True | bad |
| 28 | c1 | link | 300.0 | 300.18 | 0.18 | True | bad |
| 29 | c2 | link | 300.0 | 300.17 | 0.17 | True | good |
| 30 | c1 | link | 310.0 | 310.16 | 0.16 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.16 | 0.16 | True |  |
| 32 | c3 | link | 330.0 | 330.34 | 0.34 | True | bad |
| 33 | c1 | link | 350.0 | 350.16 | 0.16 | True | bad |
| 34 | c3 | pause | 420.0 | 420.12 | 0.12 |  |  |
| 35 | c2 | link | 430.0 | 430.34 | 0.34 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.33 | 0.33 | True | good |
| 38 | c3 | unpause | 450.0 | 450.38 | 0.38 | True |  |
| 39 | c1 | link | 460.0 | 460.35 | 0.35 | True | bad |
| 40 | c2 | link | 460.0 | 460.35 | 0.35 | True | good |
| 41 | c1 | link | 500.0 | 500.32 | 0.32 | True | good |
| 42 | c0 | link | 520.0 | 520.32 | 0.32 | True | bad |
| 43 | c1 | link | 540.0 | 540.35 | 0.35 | True | bad |
| 44 | c2 | link | 540.0 | 540.36 | 0.36 | True | bad |
| 45 | c2 | link | 550.0 | 550.14 | 0.14 | True | good |
| 46 | c1 | link | 560.0 | 560.33 | 0.33 | True | good |
| 47 | c2 | link | 570.0 | 570.32 | 0.32 | True | bad |
| 48 | c1 | link | 580.0 | 580.35 | 0.35 | True | bad |
| 49 | c2 | link | 580.0 | 580.33 | 0.33 | True | good |
| 50 | c3 | link | 590.0 | 590.33 | 0.33 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 60, 'probes_sent': 226, 'probes_answered': 224, 'accepted': 40, 'expired': 19, 'commits': 40, 'eval_skipped': 29, 'rejected_late': 18, 'rounds_skipped': 10, 'leaves': 6, 'rejoins': 3}
- traffic: sent 422.0 MB, received 415.4 MB
- peak memory (MB): clients {'c0': 328.4, 'c2': 316.4, 'c3': 307.0}, server 512.1
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.444 cores, max 1.046; top claude-desktop 0.228, cinnamon 0.088, Xorg 0.073, mintreport-tray 0.015, claude 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
