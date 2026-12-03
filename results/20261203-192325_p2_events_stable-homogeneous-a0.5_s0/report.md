# Run 20261203-192325_p2_events_stable-homogeneous-a0.5_s0

- label: **calibrated**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: rounds_done; versions: 13; wall clock: 195.7 s
- git: 7d28e1ad0e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 40.6 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.198 | 94.71/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.238 | 46.83/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.272 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.243 | 8.79/8.73 |

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1665 | 2.2974 |
| 1 | 14.5 | 0.1865 | 2.0736 |
| 2 | 27.5 | 0.5030 | 1.5683 |
| 3 | 64.8 | 0.4280 | 1.7383 |
| 4 | 77.6 | 0.5735 | 1.1754 |
| 5 | 90.5 | 0.5885 | 1.0714 |
| 6 | 103.4 | 0.6345 | 1.0144 |
| 7 | 116.3 | 0.6580 | 0.9437 |
| 8 | 129.3 | 0.6655 | 0.8735 |
| 9 | 142.2 | 0.7005 | 0.8229 |
| 10 | 155.1 | 0.7185 | 0.7889 |
| 11 | 168.1 | 0.7260 | 0.7335 |
| 12 | 181.0 | 0.6800 | 0.7926 |
| 13 | 194.0 | 0.7165 | 0.7418 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 14 | 0.60 | 0.00 | 1.34 | 0.59 | 2.88 | 10.03 |
| c1 | 12 | 1.18 | 0.00 | 1.25 | 1.17 | 3.61 | 9.30 |
| c2 | 12 | 2.90 | 0.00 | 1.35 | 2.89 | 7.16 | 5.78 |
| c3 | 13 | 5.79 | 0.00 | 1.30 | 5.77 | 12.87 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 67 | 78.29 |
| c1 | 1.0 | 0.93 | 62 | 79.24 |
| c2 | 1.0 | 1.01 | 68 | 79.71 |
| c3 | 1.0 | 0.97 | 65 | 78.57 |

Round time: {'median': 12.877, 'min': 12.787, 'max': 14.639}; aggregation: {'median': 0.0493, 'total': 0.608}
Predicted healthy round (emu/runlength.py): 13.521 s

## Timeline: planned vs applied

8 events (sha 68627659e688533b); tolerance {'default': 1.0, 'start': 2.0} s; lag median/max {'median': 0.3183, 'max': 1.0357}; late []; failed []; readback mismatches []; skipped (run ended) 0

| id | client | event | planned s | applied s | lag s | tc readback ok | note |
|---|---|---|---|---|---|---|---|
| 0 | c0 | link | 20.0 | 20.31 | 0.31 | True |  |
| 1 | c1 | pause | 25.0 | 25.11 | 0.11 |  |  |
| 2 | c2 | blackhole_on | 30.0 | 30.35 | 0.35 | True |  |
| 3 | c3 | kill | 35.0 | 35.39 | 0.39 |  |  |
| 4 | c3 | start | 45.0 | 46.04 | 1.04 | True |  |
| 5 | c1 | unpause | 55.0 | 55.10 | 0.10 |  |  |
| 6 | c2 | blackhole_off | 60.0 | 60.29 | 0.29 | True |  |
| 7 | c0 | link | 70.0 | 70.32 | 0.32 | True |  |

## Counters and memory

- counters: {'joins': 7, 'dispatched': 54, 'accepted': 51, 'commits': 13, 'leaves': 7, 'cancelled': 3, 'rejoins': 3, 'rounds_skipped': 1}
- traffic: sent 359.3 MB, received 339.4 MB
- peak memory (MB): clients {'c0': 318.3, 'c1': 313.9, 'c2': 318.3, 'c3': 315.8}, server 517.5

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
