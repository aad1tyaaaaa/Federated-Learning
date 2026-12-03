# Run 20261203-182335_p2_events_stable-homogeneous-a0.5_s0

- label: **calibrated**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: rounds_done; versions: 13; wall clock: 199.3 s
- git: 337f5d9d25 dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.8 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.205 | 94.63/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.257 | 46.51/47.17 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.221 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.234 | 8.79/8.74 |

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1665 | 2.2974 |
| 1 | 14.9 | 0.1865 | 2.0736 |
| 2 | 28.6 | 0.5030 | 1.5683 |
| 3 | 66.1 | 0.4280 | 1.7383 |
| 4 | 79.5 | 0.5735 | 1.1754 |
| 5 | 92.6 | 0.5885 | 1.0714 |
| 6 | 105.7 | 0.6345 | 1.0144 |
| 7 | 118.8 | 0.6580 | 0.9437 |
| 8 | 131.8 | 0.6655 | 0.8735 |
| 9 | 145.2 | 0.7005 | 0.8229 |
| 10 | 158.4 | 0.7185 | 0.7889 |
| 11 | 171.4 | 0.7260 | 0.7335 |
| 12 | 184.4 | 0.6800 | 0.7926 |
| 13 | 197.5 | 0.7165 | 0.7418 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 14 | 0.60 | 0.00 | 1.89 | 0.60 | 3.25 | 9.95 |
| c1 | 12 | 1.19 | 0.00 | 1.52 | 1.17 | 3.89 | 9.16 |
| c2 | 12 | 2.91 | 0.00 | 1.62 | 2.89 | 7.42 | 5.72 |
| c3 | 13 | 5.80 | 0.00 | 1.44 | 5.78 | 13.03 | 0.08 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.17 | 95 | 78.29 |
| c1 | 1.0 | 0.94 | 76 | 79.24 |
| c2 | 1.0 | 1.00 | 81 | 79.71 |
| c3 | 1.0 | 0.89 | 72 | 78.57 |

Round time: {'median': 13.037, 'min': 12.908, 'max': 15.491}; aggregation: {'median': 0.0744, 'total': 1.167}
Predicted healthy round (emu/runlength.py): 13.921 s

## Timeline: planned vs applied

8 events (sha 68627659e688533b); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.176, 'max': 1.0283}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 20.0 | 20.17 | 0.17 | True |  |
| 1 | c1 | pause | 25.0 | 25.16 | 0.16 |  |  |
| 2 | c2 | blackhole_on | 30.0 | 30.18 | 0.18 | True |  |
| 3 | c3 | kill | 35.0 | 35.25 | 0.25 |  |  |
| 4 | c3 | start | 45.0 | 46.03 | 1.03 | True |  |
| 5 | c1 | unpause | 55.0 | 55.09 | 0.09 |  |  |
| 6 | c2 | blackhole_off | 60.0 | 60.14 | 0.14 | True |  |
| 7 | c0 | link | 70.0 | 70.34 | 0.34 | True |  |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 54, 'accepted': 51, 'commits': 13, 'leaves': 7, 'cancelled': 3, 'rejoins': 3, 'rounds_skipped': 1}
- traffic: sent 359.3 MB, received 339.4 MB
- peak memory (MB): clients {'c0': 310.4, 'c1': 304.8, 'c2': 304.9, 'c3': 369.6}, server 514.2

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
