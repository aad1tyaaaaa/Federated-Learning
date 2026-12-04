# Run 20261204-143134_p5_tuning_safa_tau3_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 27; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.212 | 94.54/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.212 | 46.83/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.244 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.247 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.5659 over a 600.0 s budget; final accuracy 0.7034
- time to target 0.7: 522.8 s
- accepted updates per client: {'0': 23, '1': 17, '2': 10, '3': 4}
- traffic: down 405.9 MB (method extras 0.0), up 392.6 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.685, p50 1, p95 2, max 2; per client: c0 mean 0.217 / p95 1 / max 1 (n=23), c1 mean 0.588 / p95 2 / max 2 (n=17), c2 mean 1.4 / p95 2 / max 2 (n=10), c3 mean 2.0 / p95 2 / max 2 (n=4)
- rejected updates by reason: {'stale': 4, 'stopped': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 119.08 ms = 1.078x (1.0x), c1 101.88 ms = 0.922x (1.0x), c2 341.91 ms = 3.095x (2.0x), c3 550.6 ms = 4.984x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 8.7 | 0.4004 | 2.1530 |
| 2 | 33.8 | 0.4720 | 2.0092 |
| 3 | 59.0 | 0.3518 | 1.8930 |
| 4 | 84.2 | 0.3538 | 1.7256 |
| 5 | 109.3 | 0.3350 | 1.7279 |
| 6 | 126.9 | 0.3288 | 1.4770 |
| 7 | 152.1 | 0.4082 | 1.3554 |
| 8 | 177.3 | 0.4980 | 1.2979 |
| 9 | 197.7 | 0.5308 | 1.2125 |
| 10 | 222.8 | 0.5106 | 1.2246 |
| 11 | 238.9 | 0.5778 | 1.1407 |
| 12 | 256.7 | 0.6360 | 1.0646 |
| 13 | 281.9 | 0.6356 | 1.0475 |
| 14 | 307.1 | 0.6716 | 0.9742 |
| 15 | 332.2 | 0.6322 | 0.9707 |
| 16 | 348.0 | 0.6836 | 0.9205 |
| 17 | 373.2 | 0.6804 | 0.9085 |
| 18 | 386.5 | 0.6676 | 0.8854 |
| 19 | 411.7 | 0.6782 | 0.8452 |
| 20 | 425.0 | 0.6780 | 0.8422 |
| 21 | 450.2 | 0.6882 | 0.8208 |
| 22 | 475.4 | 0.6868 | 0.8131 |
| 23 | 500.6 | 0.6950 | 0.7762 |
| 24 | 522.8 | 0.7092 | 0.7871 |
| 25 | 548.0 | 0.6876 | 0.7966 |
| 26 | 573.2 | 0.6890 | 0.8088 |
| 27 | 591.2 | 0.7034 | 0.7720 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 23 | 3.61 | 0.01 | 2.98 | 3.63 | 9.80 | 14.59 |
| c1 | 17 | 7.72 | 0.01 | 2.55 | 6.99 | 24.25 | 9.60 |
| c2 | 10 | 13.31 | 0.01 | 8.55 | 13.74 | 36.76 | 4.95 |
| c3 | 4 | 23.39 | 2.46 | 13.77 | 23.77 | 66.77 | 0.10 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 119 | 78.85 |
| c1 | 1.0 | 0.86 | 102 | 79.09 |
| c2 | 2.0 | 2.87 | 342 | 158.56 |
| c3 | 4.0 | 4.62 | 551 | 327.11 |

Round time: {'median': 25.158, 'min': 8.667, 'max': 25.217}; aggregation: {'median': 0.0808, 'total': 2.13}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3811, 'max': 0.5422}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.44 | 0.44 | True | good |
| 1 | c1 | link | 0.0 | 0.44 | 0.44 | True | good |
| 2 | c2 | link | 0.0 | 0.45 | 0.45 | True | good |
| 3 | c3 | link | 0.0 | 0.41 | 0.41 | True | good |
| 4 | c0 | link | 10.0 | 10.35 | 0.35 | True | bad |
| 5 | c0 | link | 20.0 | 20.35 | 0.35 | True | good |
| 6 | c0 | link | 50.0 | 50.33 | 0.33 | True | bad |
| 7 | c1 | link | 70.0 | 70.38 | 0.38 | True | bad |
| 8 | c3 | link | 70.0 | 70.36 | 0.36 | True | bad |
| 9 | c1 | link | 80.0 | 80.35 | 0.35 | True | good |
| 10 | c2 | link | 80.0 | 80.35 | 0.35 | True | bad |
| 11 | c1 | link | 90.0 | 90.33 | 0.33 | True | bad |
| 12 | c0 | link | 110.0 | 110.14 | 0.14 | True | good |
| 13 | c0 | link | 130.0 | 130.54 | 0.54 | True | bad |
| 14 | c2 | link | 130.0 | 130.46 | 0.46 | True | good |
| 15 | c3 | link | 140.0 | 140.32 | 0.32 | True | good |
| 16 | c1 | link | 150.0 | 150.37 | 0.37 | True | good |
| 17 | c1 | pause | 150.0 | 150.48 | 0.48 |  |  |
| 18 | c1 | unpause | 180.0 | 180.12 | 0.12 |  |  |
| 19 | c1 | link | 190.0 | 190.35 | 0.35 | True | bad |
| 20 | c2 | link | 200.0 | 200.38 | 0.38 | True | bad |
| 21 | c1 | link | 240.0 | 240.23 | 0.23 | True | good |
| 22 | c0 | link | 250.0 | 250.42 | 0.42 | True | good |
| 23 | c1 | link | 250.0 | 250.40 | 0.40 | True | bad |
| 24 | c2 | link | 250.0 | 250.40 | 0.40 | True | good |
| 25 | c1 | link | 260.0 | 260.25 | 0.25 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.43 | 0.43 | True |  |
| 27 | c2 | link | 290.0 | 290.21 | 0.21 | True | bad |
| 28 | c1 | link | 300.0 | 300.43 | 0.43 | True | bad |
| 29 | c2 | link | 300.0 | 300.43 | 0.43 | True | good |
| 30 | c1 | link | 310.0 | 310.22 | 0.22 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.23 | 0.23 | True |  |
| 32 | c3 | link | 330.0 | 330.41 | 0.41 | True | bad |
| 33 | c1 | link | 350.0 | 350.21 | 0.21 | True | bad |
| 34 | c3 | pause | 420.0 | 420.21 | 0.21 |  |  |
| 35 | c2 | link | 430.0 | 430.26 | 0.26 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.41 | 0.41 | True | good |
| 38 | c3 | unpause | 450.0 | 450.51 | 0.51 | True |  |
| 39 | c1 | link | 460.0 | 460.27 | 0.27 | True | bad |
| 40 | c2 | link | 460.0 | 460.26 | 0.26 | True | good |
| 41 | c1 | link | 500.0 | 500.51 | 0.51 | True | good |
| 42 | c0 | link | 520.0 | 520.49 | 0.49 | True | bad |
| 43 | c1 | link | 540.0 | 540.41 | 0.41 | True | bad |
| 44 | c2 | link | 540.0 | 540.40 | 0.40 | True | bad |
| 45 | c2 | link | 550.0 | 550.27 | 0.27 | True | good |
| 46 | c1 | link | 560.0 | 560.44 | 0.44 | True | good |
| 47 | c2 | link | 570.0 | 570.42 | 0.42 | True | bad |
| 48 | c1 | link | 580.0 | 580.39 | 0.39 | True | bad |
| 49 | c2 | link | 580.0 | 580.38 | 0.38 | True | good |
| 50 | c3 | link | 590.0 | 590.38 | 0.38 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 63, 'accepted': 54, 'commits': 27, 'eval_skipped': 1, 'cancelled': 7, 'rejected_stale': 4, 'leaves': 4, 'rejoins': 3, 'accepted_resend': 1, 'rejected_stopped': 1}
- traffic: sent 405.9 MB, received 392.6 MB
- peak memory (MB): clients {'c0': 315.2, 'c2': 320.4}, server 538.6
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 2.711 cores, max 5.003; top RDD Process 1.217, firefox-bin 0.458, Isolated Web Co 0.337, cinnamon 0.196, Xorg 0.13

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
