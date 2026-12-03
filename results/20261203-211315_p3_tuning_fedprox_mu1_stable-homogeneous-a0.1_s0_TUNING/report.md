# Run 20261203-211315_p3_tuning_fedprox_mu1_stable-homogeneous-a0.1_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 44; wall clock: 601.0 s
- git: cb54dbdae9 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.208 | 94.7/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.201 | 46.83/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.221 | 18.25/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.191 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.6528 over a 600.0 s budget; final accuracy 0.7616
- time to target 0.7: 256.2 s
- accepted updates per client: {'0': 45, '1': 45, '2': 44, '3': 44}
- traffic: down 1197.8 MB (method extras 0.0), up 1191.1 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 108.71 ms = 1.344x (1.0x), c1 80.11 ms = 0.991x (1.0x), c2 81.61 ms = 1.009x (1.0x), c3 71.33 ms = 0.882x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 14.9 | 0.3744 | 2.0048 |
| 2 | 28.3 | 0.4496 | 1.6469 |
| 3 | 41.6 | 0.4474 | 1.3993 |
| 4 | 55.1 | 0.5564 | 1.2419 |
| 5 | 68.5 | 0.5494 | 1.1655 |
| 6 | 81.8 | 0.5568 | 1.0778 |
| 7 | 95.3 | 0.5830 | 1.1146 |
| 8 | 108.7 | 0.5652 | 1.0643 |
| 9 | 121.9 | 0.5932 | 1.0490 |
| 10 | 135.4 | 0.6094 | 0.9931 |
| 11 | 148.9 | 0.6276 | 0.9493 |
| 12 | 162.3 | 0.6154 | 0.9636 |
| 13 | 175.5 | 0.6682 | 0.9213 |
| 14 | 189.1 | 0.6164 | 0.9046 |
| 15 | 202.6 | 0.6352 | 0.8555 |
| 16 | 215.8 | 0.6614 | 0.8320 |
| 17 | 229.5 | 0.6760 | 0.8014 |
| 18 | 242.9 | 0.6872 | 0.8341 |
| 19 | 256.2 | 0.7126 | 0.7811 |
| 20 | 269.9 | 0.6770 | 0.7941 |
| 21 | 283.2 | 0.6988 | 0.7832 |
| 22 | 296.5 | 0.7118 | 0.7572 |
| 23 | 310.0 | 0.6780 | 0.7601 |
| 24 | 323.4 | 0.6966 | 0.7940 |
| 25 | 336.7 | 0.7250 | 0.7399 |
| 26 | 350.3 | 0.7232 | 0.7262 |
| 27 | 363.7 | 0.7128 | 0.7340 |
| 28 | 377.2 | 0.7124 | 0.7327 |
| 29 | 390.7 | 0.7224 | 0.7381 |
| 30 | 404.0 | 0.7188 | 0.7207 |
| 31 | 417.3 | 0.7066 | 0.7165 |
| 32 | 431.0 | 0.7174 | 0.7119 |
| 33 | 444.3 | 0.7370 | 0.6907 |
| 34 | 457.6 | 0.7338 | 0.6950 |
| 35 | 471.2 | 0.7260 | 0.7083 |
| 36 | 484.5 | 0.7548 | 0.6634 |
| 37 | 497.8 | 0.7502 | 0.6413 |
| 38 | 511.4 | 0.7466 | 0.6530 |
| 39 | 524.9 | 0.7262 | 0.6724 |
| 40 | 538.2 | 0.7378 | 0.6473 |
| 41 | 552.0 | 0.7658 | 0.6250 |
| 42 | 565.4 | 0.7564 | 0.6343 |
| 43 | 579.1 | 0.7224 | 0.6949 |
| 44 | 593.0 | 0.7616 | 0.6308 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.59 | 0.00 | 2.72 | 0.59 | 3.90 | 9.69 |
| c1 | 45 | 1.18 | 0.00 | 2.00 | 1.17 | 4.39 | 9.12 |
| c2 | 44 | 2.90 | 0.00 | 2.04 | 2.88 | 7.83 | 5.64 |
| c3 | 44 | 5.79 | 0.00 | 1.78 | 5.76 | 13.36 | 0.05 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.33 | 109 | 78.29 |
| c1 | 1.0 | 0.98 | 80 | 79.24 |
| c2 | 1.0 | 1.00 | 82 | 79.71 |
| c3 | 1.0 | 0.87 | 71 | 78.57 |

Round time: {'median': 13.368, 'min': 13.206, 'max': 14.868}; aggregation: {'median': 0.0414, 'total': 2.049}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 180, 'accepted': 178, 'commits': 44, 'leaves': 4, 'rejected_stopped': 1}
- traffic: sent 1197.8 MB, received 1191.1 MB
- peak memory (MB): clients {'c0': 336.1, 'c1': 332.6, 'c2': 341.0, 'c3': 337.7}, server 519.4

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
