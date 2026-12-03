# Run 20261203-215939_p3_tuning_scaffold_stable-homogeneous-a0.1_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 24; wall clock: 601.0 s
- git: ac00802392 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 75.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.21 | 94.68/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.248 | 46.82/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.252 | 18.26/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.256 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: scaffold; accuracy-time area 0.6491 over a 600.0 s budget; final accuracy 0.7634
- time to target 0.7: 273.3 s
- accepted updates per client: {'0': 25, '1': 24, '2': 24, '3': 24}
- traffic: down 1317.5 MB (method extras 658.7), up 1290.9 MB (extras 645.4)
- achieved slowdown (in-run ms/step; target): c0 72.0 ms = 1.013x (1.0x), c1 79.99 ms = 1.126x (1.0x), c2 70.09 ms = 0.987x (1.0x), c3 64.94 ms = 0.914x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 26.5 | 0.2774 | 1.8961 |
| 2 | 51.2 | 0.3776 | 1.4800 |
| 3 | 75.9 | 0.5668 | 1.1680 |
| 4 | 100.9 | 0.5916 | 1.0500 |
| 5 | 125.6 | 0.6592 | 0.9570 |
| 6 | 150.1 | 0.6242 | 1.0160 |
| 7 | 174.8 | 0.6636 | 0.8773 |
| 8 | 199.5 | 0.6260 | 0.9232 |
| 9 | 224.1 | 0.6920 | 0.8772 |
| 10 | 248.7 | 0.6798 | 0.8337 |
| 11 | 273.3 | 0.7132 | 0.8202 |
| 12 | 298.0 | 0.7200 | 0.8000 |
| 13 | 322.6 | 0.7170 | 0.8227 |
| 14 | 347.3 | 0.7244 | 0.7568 |
| 15 | 372.0 | 0.7488 | 0.7200 |
| 16 | 396.6 | 0.7314 | 0.7186 |
| 17 | 421.6 | 0.7618 | 0.6796 |
| 18 | 446.3 | 0.7480 | 0.6807 |
| 19 | 470.8 | 0.7624 | 0.6834 |
| 20 | 495.5 | 0.7696 | 0.6585 |
| 21 | 520.3 | 0.7638 | 0.6926 |
| 22 | 544.8 | 0.7558 | 0.6824 |
| 23 | 569.4 | 0.7484 | 0.6486 |
| 24 | 594.0 | 0.7634 | 0.6352 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 25 | 1.16 | 0.00 | 1.80 | 1.15 | 4.33 | 20.40 |
| c1 | 24 | 2.31 | 0.01 | 2.00 | 2.29 | 6.65 | 18.04 |
| c2 | 24 | 5.72 | 0.01 | 1.75 | 5.68 | 13.21 | 11.49 |
| c3 | 24 | 11.43 | 0.01 | 1.62 | 11.34 | 24.46 | 0.19 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 72 | 78.29 |
| c1 | 1.0 | 1.11 | 80 | 79.24 |
| c2 | 1.0 | 0.97 | 70 | 79.71 |
| c3 | 1.0 | 0.90 | 65 | 78.57 |

Round time: {'median': 24.539, 'min': 24.405, 'max': 26.24}; aggregation: {'median': 0.1082, 'total': 2.864}
Predicted healthy round (emu/runlength.py): 25.12 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 100, 'accepted': 97, 'commits': 24, 'leaves': 3}
- traffic: sent 1317.5 MB, received 1290.9 MB
- peak memory (MB): clients {'c0': 396.2, 'c1': 381.0, 'c2': 394.2}, server 660.4

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
