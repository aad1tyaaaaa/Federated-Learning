# Run 20261203-182956_p2_fedavg_stable-mild-a0.5_s0

- label: **calibrated**; scenario: network=stable, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: rounds_done; versions: 20; wall clock: 818.9 s
- git: d06eb1bf30 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 86.1 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.63 | 94.7/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.157 | 46.83/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.125 | 18.26/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.11 | 8.79/8.74 |

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 57.9 | 0.4878 | 1.5792 |
| 2 | 94.6 | 0.4746 | 1.2751 |
| 3 | 136.8 | 0.6794 | 0.9507 |
| 4 | 178.7 | 0.6932 | 0.8523 |
| 5 | 219.1 | 0.6980 | 0.8142 |
| 6 | 259.4 | 0.7282 | 0.7584 |
| 7 | 299.8 | 0.7434 | 0.7152 |
| 8 | 335.7 | 0.7500 | 0.6800 |
| 9 | 376.0 | 0.7476 | 0.6818 |
| 10 | 413.8 | 0.7632 | 0.6342 |
| 11 | 453.1 | 0.7662 | 0.6232 |
| 12 | 494.6 | 0.7676 | 0.6170 |
| 13 | 531.9 | 0.7820 | 0.5937 |
| 14 | 567.8 | 0.7822 | 0.5820 |
| 15 | 609.6 | 0.7788 | 0.5768 |
| 16 | 650.2 | 0.7844 | 0.5709 |
| 17 | 691.5 | 0.7844 | 0.5714 |
| 18 | 732.2 | 0.7976 | 0.5404 |
| 19 | 773.7 | 0.7958 | 0.5405 |
| 20 | 815.3 | 0.8030 | 0.5282 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 20 | 0.59 | 0.00 | 4.62 | 0.59 | 5.80 | 34.98 |
| c1 | 20 | 1.18 | 0.00 | 4.25 | 1.18 | 6.61 | 34.27 |
| c2 | 20 | 2.90 | 0.00 | 12.03 | 2.89 | 17.88 | 22.06 |
| c3 | 20 | 5.79 | 0.00 | 28.86 | 5.78 | 40.46 | 0.10 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 92 | 78.85 |
| c1 | 1.0 | 0.92 | 85 | 79.09 |
| c2 | 2.0 | 2.61 | 241 | 158.56 |
| c3 | 4.0 | 6.25 | 577 | 327.11 |

Round time: {'median': 40.47, 'min': 35.781, 'max': 57.705}; aggregation: {'median': 0.0939, 'total': 1.997}
Predicted healthy round (emu/runlength.py): 28.706 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 80, 'accepted': 80, 'commits': 20, 'leaves': 4}
- traffic: sent 532.4 MB, received 532.4 MB
- peak memory (MB): clients {'c0': 319.6, 'c1': 318.0, 'c2': 313.2, 'c3': 323.9}, server 527.7

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
