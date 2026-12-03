# Run 20261203-210950_p3_check_fednova_partial_stable-mild-a0.1_s0_CHECK

- label: **CHECK**; scenario: network=stable, system=mild, alpha=0.1; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 5; wall clock: 91.8 s
- git: c2e96a0ff6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 60.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.188 | 94.35/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.22 | 46.5/46.83 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.248 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.254 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fednova; accuracy-time area 0.2187 over a 90.0 s budget; final accuracy 0.4200
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 5, '1': 5, '2': 5, '3': 5}
- traffic: down 159.7 MB (method extras 0.0), up 133.1 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 106.19 ms = 1.028x (1.0x), c1 100.44 ms = 0.972x (1.0x), c2 216.31 ms = 2.094x (2.0x), c3 592.57 ms = 5.735x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 31.5 | 0.1000 | 2.2476 |
| 2 | 45.7 | 0.1790 | 2.4454 |
| 3 | 59.8 | 0.3856 | 1.6973 |
| 4 | 73.7 | 0.3006 | 2.0920 |
| 5 | 87.8 | 0.4200 | 1.6282 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 5 | 0.59 | 0.00 | 2.02 | 0.59 | 3.20 | 11.16 |
| c1 | 5 | 1.19 | 0.00 | 2.01 | 1.17 | 4.37 | 10.10 |
| c2 | 5 | 2.92 | 0.00 | 2.13 | 2.89 | 7.94 | 6.16 |
| c3 | 5 | 5.81 | 0.00 | 2.39 | 5.77 | 13.96 | 0.13 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 81 | 78.85 |
| c1 | 1.0 | 1.00 | 80 | 79.09 |
| c2 | 2.0 | 1.06 | 85 | 158.56 |
| c3 | 4.0 | 1.18 | 95 | 327.11 |

Round time: {'median': 13.969, 'min': 13.794, 'max': 31.35}; aggregation: {'median': 0.1209, 'total': 0.6}
Predicted healthy round (emu/runlength.py): 20.128 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 24, 'accepted': 20, 'commits': 5, 'leaves': 3}
- traffic: sent 159.7 MB, received 133.1 MB
- peak memory (MB): clients {'c0': 345.3, 'c1': 320.9, 'c2': 324.6}, server 514.4

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
