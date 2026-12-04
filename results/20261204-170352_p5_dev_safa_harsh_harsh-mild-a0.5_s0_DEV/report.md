# Run 20261204-170352_p5_dev_safa_harsh_harsh-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 25; wall clock: 601.0 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.207 | 94.68/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.228 | 46.49/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.218 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.229 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.5847 over a 600.0 s budget; final accuracy 0.6934
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 25, '1': 18, '2': 8}
- traffic: down 465.8 MB (method extras 0.0), up 425.9 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.314, p50 0, p95 1, max 1; per client: c0 mean 0.04 / p95 0 / max 1 (n=25), c1 mean 0.389 / p95 1 / max 1 (n=18), c2 mean 1.0 / p95 1 / max 1 (n=8)
- rejected updates by reason: {'stale': 13}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.25 ms = 1.002x (1.0x), c1 71.96 ms = 0.998x (1.0x), c2 308.94 ms = 4.285x (2.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.9 | 0.4004 | 2.1530 |
| 2 | 32.1 | 0.4720 | 2.0092 |
| 3 | 57.3 | 0.4560 | 1.7002 |
| 4 | 82.4 | 0.5046 | 1.4844 |
| 5 | 107.6 | 0.3860 | 1.3572 |
| 6 | 132.8 | 0.4972 | 1.3241 |
| 7 | 157.9 | 0.5900 | 1.2010 |
| 8 | 183.1 | 0.4748 | 1.1848 |
| 9 | 208.2 | 0.5220 | 1.1626 |
| 10 | 233.4 | 0.5474 | 1.1422 |
| 11 | 258.6 | 0.6266 | 1.0773 |
| 12 | 283.7 | 0.6152 | 1.0558 |
| 13 | 308.9 | 0.6284 | 1.0440 |
| 14 | 334.1 | 0.6446 | 0.9709 |
| 15 | 359.2 | 0.6780 | 0.9181 |
| 16 | 384.4 | 0.6604 | 0.9229 |
| 17 | 401.8 | 0.6834 | 0.8575 |
| 18 | 427.0 | 0.6898 | 0.8253 |
| 19 | 442.9 | 0.6784 | 0.8220 |
| 20 | 468.1 | 0.6768 | 0.8245 |
| 21 | 493.3 | 0.6862 | 0.8256 |
| 22 | 518.4 | 0.6898 | 0.8239 |
| 23 | 543.6 | 0.6868 | 0.7966 |
| 24 | 568.7 | 0.6860 | 0.8019 |
| 25 | 587.3 | 0.6934 | 0.7851 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 25 | 3.31 | 0.00 | 1.81 | 3.73 | 8.56 | 13.42 |
| c1 | 18 | 6.89 | 0.00 | 1.80 | 6.86 | 15.71 | 13.90 |
| c2 | 8 | 13.43 | 0.01 | 7.72 | 14.48 | 36.45 | 10.56 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 72 | 78.85 |
| c1 | 1.0 | 1.00 | 72 | 79.09 |
| c2 | 2.0 | 4.28 | 309 | 158.56 |

Round time: {'median': 25.157, 'min': 6.916, 'max': 25.185}; aggregation: {'median': 0.0563, 'total': 1.467}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3384, 'max': 0.4911}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.42 | 0.42 | True | good |
| 1 | c1 | link | 0.0 | 0.42 | 0.42 | True | good |
| 2 | c2 | link | 0.0 | 0.41 | 0.41 | True | good |
| 3 | c3 | link | 0.0 | 0.39 | 0.39 | True | good |
| 4 | c0 | link | 10.0 | 10.16 | 0.16 | True | bad |
| 5 | c0 | link | 20.0 | 20.34 | 0.34 | True | good |
| 6 | c0 | link | 50.0 | 50.33 | 0.33 | True | bad |
| 7 | c1 | link | 70.0 | 70.36 | 0.36 | True | bad |
| 8 | c3 | link | 70.0 | 70.36 | 0.36 | True | bad |
| 9 | c1 | link | 80.0 | 80.34 | 0.34 | True | good |
| 10 | c2 | link | 80.0 | 80.35 | 0.35 | True | bad |
| 11 | c1 | link | 90.0 | 90.34 | 0.34 | True | bad |
| 12 | c0 | link | 110.0 | 110.15 | 0.15 | True | good |
| 13 | c0 | link | 130.0 | 130.36 | 0.36 | True | bad |
| 14 | c2 | link | 130.0 | 130.33 | 0.33 | True | good |
| 15 | c3 | link | 140.0 | 140.34 | 0.34 | True | good |
| 16 | c1 | link | 150.0 | 150.34 | 0.34 | True | good |
| 17 | c1 | pause | 150.0 | 150.46 | 0.46 |  |  |
| 18 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 19 | c1 | link | 190.0 | 190.15 | 0.15 | True | bad |
| 20 | c2 | link | 200.0 | 200.35 | 0.35 | True | bad |
| 21 | c1 | link | 240.0 | 240.35 | 0.35 | True | good |
| 22 | c0 | link | 250.0 | 250.35 | 0.35 | True | good |
| 23 | c1 | link | 250.0 | 250.35 | 0.35 | True | bad |
| 24 | c2 | link | 250.0 | 250.33 | 0.33 | True | good |
| 25 | c1 | link | 260.0 | 260.15 | 0.15 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.33 | 0.33 | True |  |
| 27 | c2 | link | 290.0 | 290.14 | 0.14 | True | bad |
| 28 | c1 | link | 300.0 | 300.37 | 0.37 | True | bad |
| 29 | c2 | link | 300.0 | 300.39 | 0.39 | True | good |
| 30 | c1 | link | 310.0 | 310.20 | 0.20 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.18 | 0.18 | True |  |
| 32 | c3 | link | 330.0 | 330.34 | 0.34 | True | bad |
| 33 | c1 | link | 350.0 | 350.33 | 0.33 | True | bad |
| 34 | c3 | pause | 420.0 | 420.19 | 0.19 |  |  |
| 35 | c2 | link | 430.0 | 430.15 | 0.15 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.40 | 0.40 | True | good |
| 38 | c3 | unpause | 450.0 | 450.49 | 0.49 | True |  |
| 39 | c1 | link | 460.0 | 460.34 | 0.34 | True | bad |
| 40 | c2 | link | 460.0 | 460.34 | 0.34 | True | good |
| 41 | c1 | link | 500.0 | 500.34 | 0.34 | True | good |
| 42 | c0 | link | 520.0 | 520.15 | 0.15 | True | bad |
| 43 | c1 | link | 540.0 | 540.34 | 0.34 | True | bad |
| 44 | c2 | link | 540.0 | 540.34 | 0.34 | True | bad |
| 45 | c2 | link | 550.0 | 550.34 | 0.34 | True | good |
| 46 | c1 | link | 560.0 | 560.34 | 0.34 | True | good |
| 47 | c2 | link | 570.0 | 570.14 | 0.14 | True | bad |
| 48 | c1 | link | 580.0 | 580.35 | 0.35 | True | bad |
| 49 | c2 | link | 580.0 | 580.36 | 0.35 | True | good |
| 50 | c3 | link | 590.0 | 590.14 | 0.14 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 73, 'accepted': 51, 'commits': 25, 'eval_skipped': 1, 'cancelled': 19, 'rejected_stale': 13, 'leaves': 5, 'rejoins': 3}
- traffic: sent 465.8 MB, received 425.9 MB
- peak memory (MB): clients {'c0': 315.8, 'c2': 316.1}, server 535.4
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.462 cores, max 1.126; top claude-desktop 0.233, cinnamon 0.089, Xorg 0.074, claude 0.024, mintreport-tray 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
