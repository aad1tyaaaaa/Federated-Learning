# Run 20261204-010643_p3_dev_scaffold_a0.5_stable-homogeneous-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 24; wall clock: 603.1 s
- git: f82a015fb7 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 75.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.206 | 94.49/94.69 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.211 | 46.52/46.83 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.237 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.218 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: scaffold; accuracy-time area 0.6749 over a 600.0 s budget; final accuracy 0.7962
- time to target 0.7: 201.3 s
- accepted updates per client: {'0': 24, '1': 24, '2': 24, '3': 24}
- traffic: down 1304.2 MB (method extras 652.0), up 1277.6 MB (extras 638.7)
- achieved slowdown (in-run ms/step; target): c0 122.29 ms = 1.553x (1.0x), c1 80.05 ms = 1.017x (1.0x), c2 77.39 ms = 0.983x (1.0x), c3 72.5 ms = 0.921x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 27.0 | 0.3010 | 1.9659 |
| 2 | 52.0 | 0.4580 | 1.5400 |
| 3 | 76.9 | 0.5000 | 1.2443 |
| 4 | 101.7 | 0.6104 | 1.0582 |
| 5 | 126.7 | 0.6854 | 0.9548 |
| 6 | 151.5 | 0.6588 | 0.8877 |
| 7 | 176.3 | 0.6544 | 0.8425 |
| 8 | 201.3 | 0.7100 | 0.7885 |
| 9 | 226.1 | 0.7354 | 0.7273 |
| 10 | 251.0 | 0.7356 | 0.7250 |
| 11 | 275.9 | 0.7482 | 0.6704 |
| 12 | 300.7 | 0.7462 | 0.6649 |
| 13 | 325.5 | 0.7516 | 0.6695 |
| 14 | 350.8 | 0.7594 | 0.6391 |
| 15 | 375.7 | 0.7680 | 0.6316 |
| 16 | 400.5 | 0.7654 | 0.6395 |
| 17 | 425.4 | 0.7686 | 0.6193 |
| 18 | 450.2 | 0.7702 | 0.6017 |
| 19 | 475.1 | 0.7848 | 0.5755 |
| 20 | 500.0 | 0.7964 | 0.5802 |
| 21 | 524.9 | 0.7974 | 0.5572 |
| 22 | 549.7 | 0.7908 | 0.5645 |
| 23 | 574.6 | 0.7788 | 0.5947 |
| 24 | 599.4 | 0.7962 | 0.5488 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 24 | 1.16 | 0.01 | 3.06 | 1.16 | 5.50 | 19.41 |
| c1 | 24 | 2.32 | 0.01 | 2.00 | 2.30 | 6.68 | 18.17 |
| c2 | 24 | 5.71 | 0.01 | 1.94 | 5.67 | 13.40 | 11.47 |
| c3 | 24 | 11.41 | 0.01 | 1.81 | 11.35 | 24.65 | 0.21 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.53 | 122 | 78.29 |
| c1 | 1.0 | 1.00 | 80 | 79.24 |
| c2 | 1.0 | 0.97 | 77 | 79.71 |
| c3 | 1.0 | 0.91 | 72 | 78.57 |

Round time: {'median': 24.723, 'min': 24.678, 'max': 26.793}; aggregation: {'median': 0.1162, 'total': 2.844}
Predicted healthy round (emu/runlength.py): 25.12 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 100, 'accepted': 96, 'commits': 24, 'leaves': 2}
- traffic: sent 1304.2 MB, received 1277.6 MB
- peak memory (MB): clients {'c0': 385.8, 'c1': 382.5}, server 630.6
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.532 cores, max 1.355; top claude-desktop 0.242, cinnamon 0.109, Xorg 0.077, Isolated Web Co 0.03, mintreport-tray 0.016

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
