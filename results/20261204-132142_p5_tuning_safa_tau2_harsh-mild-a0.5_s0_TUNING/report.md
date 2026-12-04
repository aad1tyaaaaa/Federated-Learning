# Run 20261204-132142_p5_tuning_safa_tau2_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 26; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.215 | 94.71/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.209 | 46.82/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.25 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.231 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.5873 over a 600.0 s budget; final accuracy 0.6842
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 22, '1': 19, '2': 9}
- traffic: down 472.5 MB (method extras 0.0), up 419.2 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.38, p50 0, p95 1, max 1; per client: c0 mean 0.182 / p95 1 / max 1 (n=22), c1 mean 0.316 / p95 1 / max 1 (n=19), c2 mean 1.0 / p95 1 / max 1 (n=9)
- rejected updates by reason: {'stale': 13}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.3 ms = 1.0x (1.0x), c1 72.27 ms = 1.0x (1.0x), c2 262.68 ms = 3.634x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 8.5 | 0.4004 | 2.1530 |
| 2 | 33.6 | 0.4720 | 2.0092 |
| 3 | 58.8 | 0.4560 | 1.7002 |
| 4 | 84.0 | 0.5046 | 1.4844 |
| 5 | 109.1 | 0.3860 | 1.3572 |
| 6 | 134.3 | 0.4972 | 1.3241 |
| 7 | 159.5 | 0.5764 | 1.2159 |
| 8 | 168.0 | 0.5072 | 1.1820 |
| 9 | 193.1 | 0.4774 | 1.1629 |
| 10 | 218.3 | 0.5894 | 1.1142 |
| 11 | 243.5 | 0.6374 | 1.0432 |
| 12 | 268.6 | 0.6342 | 1.0348 |
| 13 | 293.8 | 0.6444 | 0.9920 |
| 14 | 318.9 | 0.6434 | 0.9625 |
| 15 | 344.1 | 0.6486 | 0.9758 |
| 16 | 369.2 | 0.6598 | 0.9402 |
| 17 | 377.7 | 0.6874 | 0.8418 |
| 18 | 402.8 | 0.6830 | 0.8470 |
| 19 | 419.0 | 0.6762 | 0.8481 |
| 20 | 444.2 | 0.6690 | 0.8490 |
| 21 | 466.9 | 0.6822 | 0.8328 |
| 22 | 492.1 | 0.6864 | 0.8222 |
| 23 | 502.5 | 0.6864 | 0.8144 |
| 24 | 527.6 | 0.6840 | 0.8096 |
| 25 | 552.8 | 0.6914 | 0.7926 |
| 26 | 578.0 | 0.6842 | 0.7932 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 22 | 3.42 | 0.00 | 1.81 | 3.65 | 8.85 | 15.70 |
| c1 | 19 | 6.63 | 0.00 | 1.81 | 7.29 | 18.20 | 8.31 |
| c2 | 9 | 13.81 | 0.00 | 6.57 | 14.61 | 34.74 | 4.46 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 72 | 78.85 |
| c1 | 1.0 | 1.00 | 72 | 79.09 |
| c2 | 2.0 | 3.63 | 263 | 158.56 |

Round time: {'median': 25.155, 'min': 8.426, 'max': 25.168}; aggregation: {'median': 0.0547, 'total': 1.446}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3413, 'max': 0.464}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.38 | 0.38 | True | good |
| 1 | c1 | link | 0.0 | 0.41 | 0.41 | True | good |
| 2 | c2 | link | 0.0 | 0.43 | 0.43 | True | good |
| 3 | c3 | link | 0.0 | 0.43 | 0.43 | True | good |
| 4 | c0 | link | 10.0 | 10.37 | 0.37 | True | bad |
| 5 | c0 | link | 20.0 | 20.34 | 0.34 | True | good |
| 6 | c0 | link | 50.0 | 50.35 | 0.35 | True | bad |
| 7 | c1 | link | 70.0 | 70.33 | 0.33 | True | bad |
| 8 | c3 | link | 70.0 | 70.34 | 0.34 | True | bad |
| 9 | c1 | link | 80.0 | 80.35 | 0.35 | True | good |
| 10 | c2 | link | 80.0 | 80.35 | 0.35 | True | bad |
| 11 | c1 | link | 90.0 | 90.29 | 0.29 | True | bad |
| 12 | c0 | link | 110.0 | 110.14 | 0.14 | True | good |
| 13 | c0 | link | 130.0 | 130.35 | 0.35 | True | bad |
| 14 | c2 | link | 130.0 | 130.36 | 0.36 | True | good |
| 15 | c3 | link | 140.0 | 140.34 | 0.34 | True | good |
| 16 | c1 | link | 150.0 | 150.34 | 0.34 | True | good |
| 17 | c1 | pause | 150.0 | 150.46 | 0.46 |  |  |
| 18 | c1 | unpause | 180.0 | 180.05 | 0.05 |  |  |
| 19 | c1 | link | 190.0 | 190.33 | 0.33 | True | bad |
| 20 | c2 | link | 200.0 | 200.33 | 0.33 | True | bad |
| 21 | c1 | link | 240.0 | 240.36 | 0.36 | True | good |
| 22 | c0 | link | 250.0 | 250.35 | 0.35 | True | good |
| 23 | c1 | link | 250.0 | 250.34 | 0.34 | True | bad |
| 24 | c2 | link | 250.0 | 250.35 | 0.35 | True | good |
| 25 | c1 | link | 260.0 | 260.33 | 0.33 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.15 | 0.15 | True |  |
| 27 | c2 | link | 290.0 | 290.33 | 0.33 | True | bad |
| 28 | c1 | link | 300.0 | 300.15 | 0.15 | True | bad |
| 29 | c2 | link | 300.0 | 300.18 | 0.18 | True | good |
| 30 | c1 | link | 310.0 | 310.36 | 0.36 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.35 | 0.35 | True |  |
| 32 | c3 | link | 330.0 | 330.34 | 0.34 | True | bad |
| 33 | c1 | link | 350.0 | 350.33 | 0.33 | True | bad |
| 34 | c3 | pause | 420.0 | 420.06 | 0.06 |  |  |
| 35 | c2 | link | 430.0 | 430.34 | 0.34 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.35 | 0.35 | True | good |
| 38 | c3 | unpause | 450.0 | 450.44 | 0.44 | True |  |
| 39 | c1 | link | 460.0 | 460.34 | 0.34 | True | bad |
| 40 | c2 | link | 460.0 | 460.36 | 0.36 | True | good |
| 41 | c1 | link | 500.0 | 500.33 | 0.33 | True | good |
| 42 | c0 | link | 520.0 | 520.33 | 0.33 | True | bad |
| 43 | c1 | link | 540.0 | 540.34 | 0.34 | True | bad |
| 44 | c2 | link | 540.0 | 540.34 | 0.34 | True | bad |
| 45 | c2 | link | 550.0 | 550.35 | 0.35 | True | good |
| 46 | c1 | link | 560.0 | 560.33 | 0.33 | True | good |
| 47 | c2 | link | 570.0 | 570.35 | 0.35 | True | bad |
| 48 | c1 | link | 580.0 | 580.15 | 0.15 | True | bad |
| 49 | c2 | link | 580.0 | 580.17 | 0.17 | True | good |
| 50 | c3 | link | 590.0 | 590.15 | 0.15 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 72, 'accepted': 50, 'commits': 26, 'eval_skipped': 3, 'cancelled': 19, 'rejected_stale': 13, 'leaves': 5, 'rejoins': 3}
- traffic: sent 472.5 MB, received 419.2 MB
- peak memory (MB): clients {'c0': 316.5, 'c1': 318.8, 'c2': 318.9}, server 539.2
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.47 cores, max 0.937; top claude-desktop 0.233, cinnamon 0.092, Xorg 0.076, claude 0.022, mintreport-tray 0.017

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
