# Run 20261203-213625_p3_tuning_fedprox_mu0.001_stable-homogeneous-a0.1_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 44; wall clock: 601.0 s
- git: ac00802392 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.209 | 94.7/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.223 | 46.82/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.234 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.228 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedprox; accuracy-time area 0.6962 over a 600.0 s budget; final accuracy 0.8050
- time to target 0.7: 150.4 s
- accepted updates per client: {'0': 45, '1': 45, '2': 45, '3': 44}
- traffic: down 1197.8 MB (method extras 0.0), up 1191.1 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 106.64 ms = 1.248x (1.0x), c1 85.56 ms = 1.002x (1.0x), c2 85.29 ms = 0.998x (1.0x), c3 68.26 ms = 0.799x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.7 | 0.3936 | 1.8728 |
| 2 | 29.3 | 0.5314 | 1.3581 |
| 3 | 42.7 | 0.5410 | 1.1756 |
| 4 | 56.2 | 0.5914 | 1.0927 |
| 5 | 69.7 | 0.5646 | 1.0059 |
| 6 | 83.2 | 0.5970 | 1.0007 |
| 7 | 96.7 | 0.6118 | 0.9694 |
| 8 | 110.2 | 0.6400 | 0.9096 |
| 9 | 123.7 | 0.6778 | 0.8873 |
| 10 | 137.1 | 0.6396 | 0.8427 |
| 11 | 150.4 | 0.7056 | 0.8061 |
| 12 | 163.7 | 0.6478 | 0.8573 |
| 13 | 177.2 | 0.7000 | 0.7734 |
| 14 | 190.6 | 0.6616 | 0.7788 |
| 15 | 203.9 | 0.7130 | 0.7415 |
| 16 | 217.4 | 0.6858 | 0.7490 |
| 17 | 230.9 | 0.7272 | 0.7022 |
| 18 | 244.6 | 0.7182 | 0.7161 |
| 19 | 257.9 | 0.7472 | 0.6874 |
| 20 | 271.3 | 0.7260 | 0.6903 |
| 21 | 284.5 | 0.7366 | 0.6744 |
| 22 | 297.9 | 0.7486 | 0.6559 |
| 23 | 311.2 | 0.7412 | 0.6518 |
| 24 | 324.5 | 0.7394 | 0.6467 |
| 25 | 337.8 | 0.7566 | 0.6424 |
| 26 | 351.1 | 0.7438 | 0.6432 |
| 27 | 364.4 | 0.7624 | 0.6389 |
| 28 | 377.7 | 0.7474 | 0.6392 |
| 29 | 391.0 | 0.7514 | 0.6379 |
| 30 | 404.3 | 0.7634 | 0.6211 |
| 31 | 417.5 | 0.7648 | 0.6105 |
| 32 | 431.0 | 0.7530 | 0.6071 |
| 33 | 444.3 | 0.7806 | 0.6057 |
| 34 | 457.6 | 0.7640 | 0.6080 |
| 35 | 470.9 | 0.7790 | 0.6005 |
| 36 | 484.2 | 0.7914 | 0.5805 |
| 37 | 497.5 | 0.7840 | 0.5718 |
| 38 | 510.8 | 0.8032 | 0.5549 |
| 39 | 524.0 | 0.7960 | 0.5564 |
| 40 | 537.4 | 0.7884 | 0.5707 |
| 41 | 550.8 | 0.8000 | 0.5467 |
| 42 | 564.1 | 0.8054 | 0.5550 |
| 43 | 577.4 | 0.7818 | 0.5808 |
| 44 | 590.7 | 0.8050 | 0.5328 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.59 | 0.00 | 2.67 | 0.59 | 3.85 | 9.56 |
| c1 | 45 | 1.18 | 0.00 | 2.14 | 1.17 | 4.52 | 8.99 |
| c2 | 45 | 2.90 | 0.00 | 2.13 | 2.88 | 7.92 | 5.45 |
| c3 | 44 | 5.79 | 0.00 | 1.71 | 5.76 | 13.29 | 0.05 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.25 | 107 | 78.29 |
| c1 | 1.0 | 1.00 | 86 | 79.24 |
| c2 | 1.0 | 1.00 | 85 | 79.71 |
| c3 | 1.0 | 0.80 | 68 | 78.57 |

Round time: {'median': 13.3, 'min': 13.218, 'max': 15.65}; aggregation: {'median': 0.0406, 'total': 1.954}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 180, 'accepted': 179, 'commits': 44, 'leaves': 3}
- traffic: sent 1197.8 MB, received 1191.1 MB
- peak memory (MB): clients {'c0': 339.4, 'c1': 332.6, 'c2': 332.0, 'c3': 335.4}, server 525.2

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
