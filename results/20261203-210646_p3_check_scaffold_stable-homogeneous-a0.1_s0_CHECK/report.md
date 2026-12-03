# Run 20261203-210646_p3_check_scaffold_stable-homogeneous-a0.1_s0_CHECK

- label: **CHECK**; scenario: network=stable, system=homogeneous, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 3; wall clock: 91.0 s
- git: c2e96a0ff6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 75.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.211 | 94.6/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.256 | 46.51/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.24 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.249 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: scaffold; accuracy-time area 0.3176 over a 90.0 s budget; final accuracy 0.5668
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 4, '1': 4, '2': 4, '3': 3}
- traffic: down 212.9 MB (method extras 106.5), up 199.6 MB (extras 99.8)
- achieved slowdown (in-run ms/step; target): c0 66.37 ms = 0.968x (1.0x), c1 72.68 ms = 1.06x (1.0x), c2 70.78 ms = 1.032x (1.0x), c3 65.51 ms = 0.955x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 26.5 | 0.2774 | 1.8961 |
| 2 | 51.2 | 0.3776 | 1.4800 |
| 3 | 75.8 | 0.5668 | 1.1680 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 4 | 1.16 | 0.01 | 1.66 | 1.15 | 4.03 | 20.67 |
| c1 | 4 | 2.31 | 0.00 | 1.82 | 2.30 | 6.46 | 18.05 |
| c2 | 4 | 5.74 | 0.01 | 1.77 | 5.68 | 13.23 | 11.45 |
| c3 | 3 | 11.43 | 0.01 | 1.64 | 11.38 | 24.50 | 0.17 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.94 | 66 | 78.29 |
| c1 | 1.0 | 1.03 | 73 | 79.24 |
| c2 | 1.0 | 1.00 | 71 | 79.71 |
| c3 | 1.0 | 0.93 | 66 | 78.57 |

Round time: {'median': 24.574, 'min': 24.56, 'max': 26.316}; aggregation: {'median': 0.1072, 'total': 0.334}
Predicted healthy round (emu/runlength.py): 25.12 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 16, 'accepted': 15, 'commits': 3, 'leaves': 3}
- traffic: sent 212.9 MB, received 199.6 MB
- peak memory (MB): clients {'c0': 407.2, 'c1': 373.8, 'c2': 387.6, 'c3': 383.2}, server 617.4

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
