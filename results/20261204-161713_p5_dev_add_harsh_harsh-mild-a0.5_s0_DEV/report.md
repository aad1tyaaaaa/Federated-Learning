# Run 20261204-161713_p5_dev_add_harsh_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 36; wall clock: 601.0 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.14 | 93.01/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.154 | 46.49/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.172 | 18.26/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.13 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.5078 over a 600.0 s budget; final accuracy 0.6506
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 33, '1': 3, '2': 1}
- traffic: down 352.7 MB (method extras 0.0), up 352.7 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=33), c1 mean 0.0 / p95 0 / max 0 (n=3), c2 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'late': 16}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 83.66 ms = 1.044x (1.0x), c1 76.59 ms = 0.956x (1.0x), c2 294.52 ms = 3.676x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.2 | 0.3022 | 2.8253 |
| 2 | 33.6 | 0.3044 | 2.8188 |
| 3 | 41.0 | 0.3782 | 2.7026 |
| 4 | 48.5 | 0.4444 | 2.6111 |
| 5 | 118.8 | 0.4298 | 2.3017 |
| 6 | 192.6 | 0.4874 | 1.7320 |
| 7 | 235.7 | 0.4634 | 1.8917 |
| 8 | 253.8 | 0.4194 | 2.0220 |
| 9 | 275.2 | 0.5272 | 1.1724 |
| 10 | 284.9 | 0.4574 | 1.5378 |
| 11 | 293.3 | 0.4692 | 1.7857 |
| 12 | 302.5 | 0.4562 | 1.5974 |
| 13 | 312.3 | 0.4928 | 1.6039 |
| 14 | 337.6 | 0.5734 | 1.2181 |
| 15 | 346.0 | 0.5324 | 1.2472 |
| 16 | 354.7 | 0.5242 | 1.3876 |
| 17 | 363.7 | 0.5696 | 1.1772 |
| 18 | 371.8 | 0.5120 | 1.3826 |
| 19 | 379.8 | 0.6172 | 1.1793 |
| 20 | 388.7 | 0.5606 | 1.2629 |
| 21 | 397.2 | 0.5064 | 1.5455 |
| 22 | 405.8 | 0.5704 | 1.4431 |
| 23 | 414.6 | 0.5830 | 1.3015 |
| 24 | 422.5 | 0.5984 | 1.2530 |
| 25 | 432.3 | 0.5740 | 1.4024 |
| 26 | 440.2 | 0.6048 | 1.2885 |
| 27 | 447.2 | 0.6192 | 1.1857 |
| 28 | 456.4 | 0.6640 | 1.0882 |
| 29 | 464.7 | 0.6522 | 1.1926 |
| 30 | 472.5 | 0.6434 | 1.1159 |
| 31 | 479.8 | 0.6166 | 1.2991 |
| 32 | 488.7 | 0.6366 | 1.3150 |
| 33 | 497.2 | 0.5952 | 1.3621 |
| 34 | 504.7 | 0.6420 | 1.1473 |
| 35 | 513.9 | 0.6006 | 1.2824 |
| 36 | 539.3 | 0.6506 | 1.0776 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 33 | 3.22 | 0.00 | 2.09 | 3.05 | 8.52 | 0.02 |
| c1 | 3 | 6.43 | 0.00 | 1.92 | 6.89 | 15.24 | 48.34 |
| c2 | 1 | 12.40 | 0.00 | 7.36 | 12.37 | 32.13 |  |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 84 | 78.85 |
| c1 | 1.0 | 0.92 | 77 | 79.09 |
| c2 | 2.0 | 3.52 | 295 | 158.56 |

Round time: {'median': 8.691, 'min': 6.14, 'max': 32.133}; aggregation: {'median': 0.0181, 'total': 0.781}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3197, 'max': 0.5273}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.35 | 0.35 | True | good |
| 1 | c1 | link | 0.0 | 0.37 | 0.37 | True | good |
| 2 | c2 | link | 0.0 | 0.35 | 0.35 | True | good |
| 3 | c3 | link | 0.0 | 0.37 | 0.37 | True | good |
| 4 | c0 | link | 10.0 | 10.13 | 0.13 | True | bad |
| 5 | c0 | link | 20.0 | 20.32 | 0.32 | True | good |
| 6 | c0 | link | 50.0 | 50.38 | 0.38 | True | bad |
| 7 | c1 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 8 | c3 | link | 70.0 | 70.36 | 0.36 | True | bad |
| 9 | c1 | link | 80.0 | 80.34 | 0.34 | True | good |
| 10 | c2 | link | 80.0 | 80.33 | 0.33 | True | bad |
| 11 | c1 | link | 90.0 | 90.32 | 0.32 | True | bad |
| 12 | c0 | link | 110.0 | 110.33 | 0.33 | True | good |
| 13 | c0 | link | 130.0 | 130.17 | 0.17 | True | bad |
| 14 | c2 | link | 130.0 | 130.19 | 0.19 | True | good |
| 15 | c3 | link | 140.0 | 140.31 | 0.31 | True | good |
| 16 | c1 | link | 150.0 | 150.17 | 0.17 | True | good |
| 17 | c1 | pause | 150.0 | 150.23 | 0.23 |  |  |
| 18 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 19 | c1 | link | 190.0 | 190.32 | 0.32 | True | bad |
| 20 | c2 | link | 200.0 | 200.35 | 0.35 | True | bad |
| 21 | c1 | link | 240.0 | 240.36 | 0.36 | True | good |
| 22 | c0 | link | 250.0 | 250.32 | 0.32 | True | good |
| 23 | c1 | link | 250.0 | 250.34 | 0.34 | True | bad |
| 24 | c2 | link | 250.0 | 250.32 | 0.32 | True | good |
| 25 | c1 | link | 260.0 | 260.34 | 0.34 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.41 | 0.41 | True |  |
| 27 | c2 | link | 290.0 | 290.18 | 0.18 | True | bad |
| 28 | c1 | link | 300.0 | 300.21 | 0.21 | True | bad |
| 29 | c2 | link | 300.0 | 300.22 | 0.22 | True | good |
| 30 | c1 | link | 310.0 | 310.38 | 0.38 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.38 | 0.38 | True |  |
| 32 | c3 | link | 330.0 | 330.16 | 0.16 | True | bad |
| 33 | c1 | link | 350.0 | 350.22 | 0.22 | True | bad |
| 34 | c3 | pause | 420.0 | 420.09 | 0.09 |  |  |
| 35 | c2 | link | 430.0 | 430.44 | 0.44 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.43 | 0.43 | True | good |
| 38 | c3 | unpause | 450.0 | 450.53 | 0.53 | True |  |
| 39 | c1 | link | 460.0 | 460.17 | 0.17 | True | bad |
| 40 | c2 | link | 460.0 | 460.16 | 0.16 | True | good |
| 41 | c1 | link | 500.0 | 500.14 | 0.14 | True | good |
| 42 | c0 | link | 520.0 | 520.31 | 0.31 | True | bad |
| 43 | c1 | link | 540.0 | 540.17 | 0.17 | True | bad |
| 44 | c2 | link | 540.0 | 540.21 | 0.21 | True | bad |
| 45 | c2 | link | 550.0 | 550.27 | 0.27 | True | good |
| 46 | c1 | link | 560.0 | 560.32 | 0.32 | True | good |
| 47 | c2 | link | 570.0 | 570.32 | 0.32 | True | bad |
| 48 | c1 | link | 580.0 | 580.14 | 0.14 | True | bad |
| 49 | c2 | link | 580.0 | 580.13 | 0.13 | True | good |
| 50 | c3 | link | 590.0 | 590.33 | 0.33 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 55, 'accepted': 37, 'expired': 17, 'commits': 36, 'eval_skipped': 28, 'rejected_late': 16, 'rounds_skipped': 15, 'leaves': 5, 'rejoins': 3}
- traffic: sent 352.7 MB, received 352.7 MB
- peak memory (MB): clients {'c2': 318.2, 'c3': 317.4}, server 565.4
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.952 cores, max 4.231; top firefox-bin 0.275, Isolated Web Co 0.256, claude-desktop 0.151, cinnamon 0.084, Xorg 0.056

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
