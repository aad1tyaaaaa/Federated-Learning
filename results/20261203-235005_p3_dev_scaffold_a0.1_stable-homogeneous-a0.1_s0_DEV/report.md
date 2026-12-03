# Run 20261203-235005_p3_dev_scaffold_a0.1_stable-homogeneous-a0.1_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 24; wall clock: 601.0 s
- git: d6c5934e0f dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 75.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.218 | 94.59/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.257 | 46.52/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.249 | 18.26/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.269 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: scaffold; accuracy-time area 0.6493 over a 600.0 s budget; final accuracy 0.7634
- time to target 0.7: 272.9 s
- accepted updates per client: {'0': 25, '1': 25, '2': 24, '3': 24}
- traffic: down 1317.5 MB (method extras 658.7), up 1304.2 MB (extras 652.0)
- achieved slowdown (in-run ms/step; target): c0 105.14 ms = 1.529x (1.0x), c1 65.65 ms = 0.954x (1.0x), c2 71.57 ms = 1.04x (1.0x), c3 66.01 ms = 0.96x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 26.4 | 0.2774 | 1.8961 |
| 2 | 51.2 | 0.3776 | 1.4800 |
| 3 | 75.8 | 0.5668 | 1.1680 |
| 4 | 100.4 | 0.5916 | 1.0500 |
| 5 | 125.2 | 0.6592 | 0.9570 |
| 6 | 149.8 | 0.6242 | 1.0160 |
| 7 | 174.4 | 0.6636 | 0.8773 |
| 8 | 198.9 | 0.6260 | 0.9232 |
| 9 | 223.5 | 0.6920 | 0.8772 |
| 10 | 248.1 | 0.6798 | 0.8337 |
| 11 | 272.9 | 0.7132 | 0.8202 |
| 12 | 297.5 | 0.7200 | 0.8000 |
| 13 | 322.1 | 0.7170 | 0.8227 |
| 14 | 346.8 | 0.7244 | 0.7568 |
| 15 | 371.4 | 0.7488 | 0.7200 |
| 16 | 396.1 | 0.7314 | 0.7186 |
| 17 | 420.8 | 0.7618 | 0.6796 |
| 18 | 445.4 | 0.7480 | 0.6807 |
| 19 | 470.1 | 0.7624 | 0.6834 |
| 20 | 494.7 | 0.7696 | 0.6585 |
| 21 | 519.3 | 0.7638 | 0.6926 |
| 22 | 543.9 | 0.7558 | 0.6824 |
| 23 | 568.6 | 0.7484 | 0.6486 |
| 24 | 593.2 | 0.7634 | 0.6352 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 25 | 1.16 | 0.00 | 2.63 | 1.15 | 5.02 | 19.64 |
| c1 | 25 | 2.31 | 0.01 | 1.64 | 2.29 | 6.32 | 18.28 |
| c2 | 24 | 5.70 | 0.01 | 1.79 | 5.67 | 13.23 | 11.40 |
| c3 | 24 | 11.39 | 0.01 | 1.65 | 11.34 | 24.44 | 0.17 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.47 | 105 | 78.29 |
| c1 | 1.0 | 0.92 | 66 | 79.24 |
| c2 | 1.0 | 1.00 | 72 | 79.71 |
| c3 | 1.0 | 0.92 | 66 | 78.57 |

Round time: {'median': 24.517, 'min': 24.43, 'max': 26.309}; aggregation: {'median': 0.0862, 'total': 2.237}
Predicted healthy round (emu/runlength.py): 25.12 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 100, 'accepted': 98, 'commits': 24, 'leaves': 3}
- traffic: sent 1317.5 MB, received 1304.2 MB
- peak memory (MB): clients {'c0': 389.9, 'c1': 380.9, 'c2': 391.5}, server 640.0

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
