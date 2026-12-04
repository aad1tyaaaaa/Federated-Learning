# Run 20261204-183847_p55_add_check_add_th1.5_eps0.5_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 38; wall clock: 601.0 s
- git: 530ff33d3d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.188 | 94.7/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.167 | 46.78/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.193 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.199 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.4724 over a 600.0 s budget; final accuracy 0.6470
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 35, '1': 2, '2': 1}
- traffic: down 411.3 MB (method extras 0.0), up 391.4 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=35), c1 mean 0.0 / p95 0 / max 0 (n=2), c2 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'late': 16}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 63.2 ms = 0.937x (1.0x), c1 71.7 ms = 1.063x (1.0x), c2 299.96 ms = 4.447x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 33.4 | 0.2294 | 2.8553 |
| 2 | 40.6 | 0.2920 | 2.8780 |
| 3 | 54.0 | 0.2890 | 2.3420 |
| 4 | 124.4 | 0.3812 | 2.2998 |
| 5 | 134.9 | 0.3998 | 2.3785 |
| 6 | 195.5 | 0.4294 | 2.0323 |
| 7 | 220.2 | 0.4482 | 1.6283 |
| 8 | 243.9 | 0.4346 | 1.6699 |
| 9 | 256.7 | 0.4702 | 1.7031 |
| 10 | 265.0 | 0.4562 | 1.6384 |
| 11 | 274.4 | 0.4720 | 1.8606 |
| 12 | 280.6 | 0.4512 | 1.6334 |
| 13 | 288.7 | 0.4856 | 1.6823 |
| 14 | 296.7 | 0.4670 | 1.6990 |
| 15 | 304.4 | 0.5018 | 1.6876 |
| 16 | 313.3 | 0.5156 | 1.7553 |
| 17 | 320.6 | 0.5430 | 1.4527 |
| 18 | 328.7 | 0.4884 | 1.6743 |
| 19 | 336.1 | 0.5834 | 1.4374 |
| 20 | 344.4 | 0.5170 | 1.5748 |
| 21 | 352.4 | 0.4878 | 1.7962 |
| 22 | 361.0 | 0.5514 | 1.6472 |
| 23 | 368.3 | 0.5672 | 1.5780 |
| 24 | 375.2 | 0.5882 | 1.4745 |
| 25 | 382.1 | 0.5570 | 1.6068 |
| 26 | 427.7 | 0.5296 | 1.3681 |
| 27 | 434.6 | 0.5880 | 1.2991 |
| 28 | 441.7 | 0.6448 | 1.1646 |
| 29 | 449.8 | 0.6230 | 1.3085 |
| 30 | 457.0 | 0.6190 | 1.2861 |
| 31 | 464.7 | 0.5994 | 1.4925 |
| 32 | 472.4 | 0.6180 | 1.4776 |
| 33 | 480.6 | 0.5824 | 1.4919 |
| 34 | 488.0 | 0.6268 | 1.3493 |
| 35 | 495.6 | 0.5844 | 1.4170 |
| 36 | 503.3 | 0.5878 | 1.5182 |
| 37 | 511.4 | 0.6580 | 1.2229 |
| 38 | 535.1 | 0.6470 | 1.0697 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 35 | 3.14 | 0.00 | 1.58 | 3.05 | 7.92 | 0.02 |
| c1 | 2 | 4.97 | 0.00 | 1.79 | 6.62 | 13.38 | 102.55 |
| c2 | 1 | 11.12 | 0.00 | 7.50 | 12.66 | 31.28 |  |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.88 | 63 | 78.85 |
| c1 | 1.0 | 1.00 | 72 | 79.09 |
| c2 | 2.0 | 4.18 | 300 | 158.56 |

Round time: {'median': 8.091, 'min': 6.166, 'max': 37.007}; aggregation: {'median': 0.0134, 'total': 0.606}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3145, 'max': 0.491}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.36 | 0.36 | True | good |
| 1 | c1 | link | 0.0 | 0.37 | 0.37 | True | good |
| 2 | c2 | link | 0.0 | 0.35 | 0.35 | True | good |
| 3 | c3 | link | 0.0 | 0.37 | 0.37 | True | good |
| 4 | c0 | link | 10.0 | 10.45 | 0.45 | True | bad |
| 5 | c0 | link | 20.0 | 20.33 | 0.33 | True | good |
| 6 | c0 | link | 50.0 | 50.34 | 0.34 | True | bad |
| 7 | c1 | link | 70.0 | 70.19 | 0.19 | True | bad |
| 8 | c3 | link | 70.0 | 70.16 | 0.16 | True | bad |
| 9 | c1 | link | 80.0 | 80.22 | 0.22 | True | good |
| 10 | c2 | link | 80.0 | 80.20 | 0.20 | True | bad |
| 11 | c1 | link | 90.0 | 90.40 | 0.40 | True | bad |
| 12 | c0 | link | 110.0 | 110.38 | 0.38 | True | good |
| 13 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 14 | c2 | link | 130.0 | 130.36 | 0.36 | True | good |
| 15 | c3 | link | 140.0 | 140.36 | 0.36 | True | good |
| 16 | c1 | link | 150.0 | 150.36 | 0.36 | True | good |
| 17 | c1 | pause | 150.0 | 150.49 | 0.49 |  |  |
| 18 | c1 | unpause | 180.0 | 180.06 | 0.06 |  |  |
| 19 | c1 | link | 190.0 | 190.35 | 0.35 | True | bad |
| 20 | c2 | link | 200.0 | 200.29 | 0.29 | True | bad |
| 21 | c1 | link | 240.0 | 240.16 | 0.16 | True | good |
| 22 | c0 | link | 250.0 | 250.32 | 0.32 | True | good |
| 23 | c1 | link | 250.0 | 250.32 | 0.32 | True | bad |
| 24 | c2 | link | 250.0 | 250.35 | 0.35 | True | good |
| 25 | c1 | link | 260.0 | 260.31 | 0.31 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.13 | 0.13 | True |  |
| 27 | c2 | link | 290.0 | 290.30 | 0.30 | True | bad |
| 28 | c1 | link | 300.0 | 300.17 | 0.17 | True | bad |
| 29 | c2 | link | 300.0 | 300.14 | 0.14 | True | good |
| 30 | c1 | link | 310.0 | 310.17 | 0.17 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.14 | 0.14 | True |  |
| 32 | c3 | link | 330.0 | 330.30 | 0.30 | True | bad |
| 33 | c1 | link | 350.0 | 350.26 | 0.26 | True | bad |
| 34 | c3 | pause | 420.0 | 420.12 | 0.12 |  |  |
| 35 | c2 | link | 430.0 | 430.13 | 0.13 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.31 | 0.31 | True | good |
| 38 | c3 | unpause | 450.0 | 450.40 | 0.40 | True |  |
| 39 | c1 | link | 460.0 | 460.32 | 0.32 | True | bad |
| 40 | c2 | link | 460.0 | 460.31 | 0.31 | True | good |
| 41 | c1 | link | 500.0 | 500.14 | 0.14 | True | good |
| 42 | c0 | link | 520.0 | 520.33 | 0.33 | True | bad |
| 43 | c1 | link | 540.0 | 540.32 | 0.32 | True | bad |
| 44 | c2 | link | 540.0 | 540.33 | 0.33 | True | bad |
| 45 | c2 | link | 550.0 | 550.31 | 0.31 | True | good |
| 46 | c1 | link | 560.0 | 560.33 | 0.33 | True | good |
| 47 | c2 | link | 570.0 | 570.33 | 0.33 | True | bad |
| 48 | c1 | link | 580.0 | 580.15 | 0.15 | True | bad |
| 49 | c2 | link | 580.0 | 580.15 | 0.15 | True | good |
| 50 | c3 | link | 590.0 | 590.30 | 0.30 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 57, 'probes_sent': 246, 'probes_answered': 244, 'expired': 17, 'rounds_skipped': 14, 'rejected_late': 16, 'accepted': 38, 'commits': 38, 'eval_skipped': 28, 'leaves': 5, 'cancelled': 1, 'rejoins': 3}
- traffic: sent 411.3 MB, received 391.4 MB
- peak memory (MB): clients {'c1': 321.6, 'c2': 313.8, 'c3': 190.7}, server 534.6
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.834 cores, max 2.461; top Isolated Web Co 0.289, firefox-bin 0.219, claude-desktop 0.106, cinnamon 0.09, Xorg 0.051

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
