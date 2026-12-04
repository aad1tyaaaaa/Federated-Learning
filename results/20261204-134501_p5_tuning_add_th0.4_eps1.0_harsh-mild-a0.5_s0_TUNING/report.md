# Run 20261204-134501_p5_tuning_add_th0.4_eps1.0_harsh-mild-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=harsh, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 41; wall clock: 601.0 s
- git: f46acfc26d dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.174 | 94.38/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.21 | 46.83/46.83 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.21 | 18.26/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.224 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.4673 over a 600.0 s budget; final accuracy 0.5636
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 40, '1': 1}
- traffic: down 379.3 MB (method extras 0.0), up 372.7 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=40), c1 mean 0.0 / p95 0 / max 0 (n=1)
- rejected updates by reason: {'late': 15}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.13 ms = 1.003x (1.0x), c1 71.71 ms = 0.997x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 7.8 | 0.3022 | 2.8253 |
| 2 | 40.0 | 0.3044 | 2.8188 |
| 3 | 47.6 | 0.3782 | 2.7026 |
| 4 | 117.1 | 0.3806 | 2.4630 |
| 5 | 123.6 | 0.4522 | 2.1917 |
| 6 | 130.3 | 0.3406 | 2.9212 |
| 7 | 243.4 | 0.4674 | 2.2271 |
| 8 | 256.8 | 0.4498 | 2.1636 |
| 9 | 265.3 | 0.4504 | 2.2831 |
| 10 | 274.7 | 0.4418 | 2.0229 |
| 11 | 281.2 | 0.4738 | 2.0901 |
| 12 | 290.0 | 0.4604 | 2.0597 |
| 13 | 299.0 | 0.4924 | 2.0847 |
| 14 | 307.1 | 0.4898 | 2.0921 |
| 15 | 315.4 | 0.5172 | 1.7891 |
| 16 | 323.0 | 0.4698 | 2.0813 |
| 17 | 331.9 | 0.5470 | 1.7300 |
| 18 | 340.3 | 0.4840 | 1.8469 |
| 19 | 348.2 | 0.4770 | 2.2253 |
| 20 | 357.8 | 0.5268 | 1.9574 |
| 21 | 366.5 | 0.5546 | 1.8915 |
| 22 | 374.2 | 0.5746 | 1.7860 |
| 23 | 381.6 | 0.5434 | 1.9161 |
| 24 | 388.9 | 0.5588 | 1.7649 |
| 25 | 397.8 | 0.5608 | 1.6741 |
| 26 | 405.1 | 0.6362 | 1.4634 |
| 27 | 412.7 | 0.5856 | 1.6616 |
| 28 | 421.3 | 0.5988 | 1.5787 |
| 29 | 428.9 | 0.5786 | 1.8444 |
| 30 | 437.8 | 0.5822 | 1.8502 |
| 31 | 446.0 | 0.5644 | 1.7835 |
| 32 | 455.2 | 0.6138 | 1.6326 |
| 33 | 463.5 | 0.5736 | 1.6678 |
| 34 | 472.2 | 0.5736 | 1.8201 |
| 35 | 480.4 | 0.6522 | 1.4550 |
| 36 | 488.6 | 0.6258 | 1.5342 |
| 37 | 497.3 | 0.6086 | 1.6193 |
| 38 | 506.2 | 0.6456 | 1.4053 |
| 39 | 514.3 | 0.6408 | 1.5114 |
| 40 | 524.7 | 0.5902 | 1.7136 |
| 41 | 564.5 | 0.5636 | 1.5573 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 40 | 3.09 | 0.00 | 1.80 | 3.18 | 8.36 | 0.03 |
| c1 | 1 | 14.65 | 0.00 | 1.79 | 11.12 | 27.57 | 13.70 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 72 | 78.85 |
| c1 | 1.0 | 0.99 | 72 | 79.09 |

Round time: {'median': 8.362, 'min': 6.452, 'max': 27.572}; aggregation: {'median': 0.0201, 'total': 0.852}
Predicted healthy round (emu/runlength.py): 20.128 s

## Timeline: planned vs applied

51 events (sha a4094e5c69ccd06e); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3331, 'max': 0.4285}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 0.0 | 0.39 | 0.39 | True | good |
| 1 | c1 | link | 0.0 | 0.38 | 0.38 | True | good |
| 2 | c2 | link | 0.0 | 0.41 | 0.41 | True | good |
| 3 | c3 | link | 0.0 | 0.38 | 0.38 | True | good |
| 4 | c0 | link | 10.0 | 10.39 | 0.39 | True | bad |
| 5 | c0 | link | 20.0 | 20.33 | 0.33 | True | good |
| 6 | c0 | link | 50.0 | 50.35 | 0.35 | True | bad |
| 7 | c1 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 8 | c3 | link | 70.0 | 70.35 | 0.35 | True | bad |
| 9 | c1 | link | 80.0 | 80.35 | 0.35 | True | good |
| 10 | c2 | link | 80.0 | 80.34 | 0.34 | True | bad |
| 11 | c1 | link | 90.0 | 90.34 | 0.34 | True | bad |
| 12 | c0 | link | 110.0 | 110.34 | 0.34 | True | good |
| 13 | c0 | link | 130.0 | 130.16 | 0.16 | True | bad |
| 14 | c2 | link | 130.0 | 130.15 | 0.15 | True | good |
| 15 | c3 | link | 140.0 | 140.33 | 0.33 | True | good |
| 16 | c1 | link | 150.0 | 150.32 | 0.32 | True | good |
| 17 | c1 | pause | 150.0 | 150.43 | 0.43 |  |  |
| 18 | c1 | unpause | 180.0 | 180.11 | 0.11 |  |  |
| 19 | c1 | link | 190.0 | 190.34 | 0.34 | True | bad |
| 20 | c2 | link | 200.0 | 200.33 | 0.33 | True | bad |
| 21 | c1 | link | 240.0 | 240.33 | 0.33 | True | good |
| 22 | c0 | link | 250.0 | 250.31 | 0.31 | True | good |
| 23 | c1 | link | 250.0 | 250.33 | 0.33 | True | bad |
| 24 | c2 | link | 250.0 | 250.32 | 0.32 | True | good |
| 25 | c1 | link | 260.0 | 260.14 | 0.14 | True | good |
| 26 | c2 | blackhole_on | 270.0 | 270.17 | 0.17 | True |  |
| 27 | c2 | link | 290.0 | 290.34 | 0.34 | True | bad |
| 28 | c1 | link | 300.0 | 300.35 | 0.35 | True | bad |
| 29 | c2 | link | 300.0 | 300.35 | 0.35 | True | good |
| 30 | c1 | link | 310.0 | 310.16 | 0.16 | True | good |
| 31 | c2 | blackhole_off | 310.0 | 310.16 | 0.16 | True |  |
| 32 | c3 | link | 330.0 | 330.30 | 0.30 | True | bad |
| 33 | c1 | link | 350.0 | 350.32 | 0.32 | True | bad |
| 34 | c3 | pause | 420.0 | 420.11 | 0.11 |  |  |
| 35 | c2 | link | 430.0 | 430.35 | 0.35 | True | bad |
| 36 | c3 | link | 440.0 | 440.00 | 0.00 |  | paused |
| 37 | c1 | link | 450.0 | 450.20 | 0.20 | True | good |
| 38 | c3 | unpause | 450.0 | 450.24 | 0.24 | True |  |
| 39 | c1 | link | 460.0 | 460.17 | 0.17 | True | bad |
| 40 | c2 | link | 460.0 | 460.15 | 0.15 | True | good |
| 41 | c1 | link | 500.0 | 500.15 | 0.15 | True | good |
| 42 | c0 | link | 520.0 | 520.30 | 0.30 | True | bad |
| 43 | c1 | link | 540.0 | 540.36 | 0.36 | True | bad |
| 44 | c2 | link | 540.0 | 540.37 | 0.37 | True | bad |
| 45 | c2 | link | 550.0 | 550.34 | 0.34 | True | good |
| 46 | c1 | link | 560.0 | 560.33 | 0.33 | True | good |
| 47 | c2 | link | 570.0 | 570.32 | 0.32 | True | bad |
| 48 | c1 | link | 580.0 | 580.35 | 0.35 | True | bad |
| 49 | c2 | link | 580.0 | 580.34 | 0.34 | True | good |
| 50 | c3 | link | 590.0 | 590.34 | 0.34 | True | bad |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 57, 'accepted': 41, 'expired': 15, 'commits': 41, 'eval_skipped': 35, 'rejected_late': 15, 'rounds_skipped': 12, 'leaves': 7, 'rejoins': 3}
- traffic: sent 379.3 MB, received 372.7 MB
- peak memory (MB): clients {'c0': 316.7, 'c1': 315.9, 'c2': 308.7, 'c3': 303.8}, server 487.6
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.453 cores, max 1.065; top claude-desktop 0.223, cinnamon 0.088, Xorg 0.075, claude 0.022, mintreport-tray 0.015

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
