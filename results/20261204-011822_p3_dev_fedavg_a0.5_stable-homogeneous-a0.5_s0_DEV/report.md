# Run 20261204-011822_p3_dev_fedavg_a0.5_stable-homogeneous-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=homogeneous, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 44; wall clock: 601.0 s
- git: f82a015fb7 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 41.7 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.29 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.185 | 94.39/94.7 |
| c1 | 1.0 | 1.000 | 79.24 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.224 | 46.82/46.82 |
| c2 | 1.0 | 0.970 | 79.71 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.231 | 18.27/18.52 |
| c3 | 1.0 | 1.000 | 78.57 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.255 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedavg; accuracy-time area 0.7236 over a 600.0 s budget; final accuracy 0.8080
- time to target 0.7: 123.1 s
- accepted updates per client: {'0': 45, '1': 44, '2': 44, '3': 44}
- traffic: down 1197.8 MB (method extras 0.0), up 1177.8 MB (extras 0.0)
- achieved slowdown (in-run ms/step; target): c0 106.46 ms = 1.261x (1.0x), c1 80.0 ms = 0.948x (1.0x), c2 88.86 ms = 1.052x (1.0x), c3 72.41 ms = 0.858x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 15.5 | 0.3270 | 1.9621 |
| 2 | 28.9 | 0.4444 | 1.5173 |
| 3 | 42.4 | 0.4728 | 1.2664 |
| 4 | 55.8 | 0.6258 | 1.0626 |
| 5 | 69.3 | 0.6538 | 0.9950 |
| 6 | 82.7 | 0.6386 | 0.9414 |
| 7 | 96.2 | 0.6746 | 0.8707 |
| 8 | 109.6 | 0.6842 | 0.8292 |
| 9 | 123.1 | 0.7152 | 0.7725 |
| 10 | 136.5 | 0.7046 | 0.7867 |
| 11 | 150.0 | 0.7260 | 0.7209 |
| 12 | 163.4 | 0.7418 | 0.7064 |
| 13 | 176.9 | 0.7312 | 0.7113 |
| 14 | 190.4 | 0.7464 | 0.6946 |
| 15 | 204.0 | 0.7470 | 0.6843 |
| 16 | 217.4 | 0.7498 | 0.6790 |
| 17 | 231.0 | 0.7494 | 0.6701 |
| 18 | 244.5 | 0.7664 | 0.6346 |
| 19 | 257.9 | 0.7636 | 0.6333 |
| 20 | 271.4 | 0.7738 | 0.6192 |
| 21 | 284.8 | 0.7820 | 0.5976 |
| 22 | 298.3 | 0.7706 | 0.6079 |
| 23 | 311.7 | 0.7544 | 0.6428 |
| 24 | 325.2 | 0.7770 | 0.5997 |
| 25 | 338.7 | 0.7878 | 0.5776 |
| 26 | 352.2 | 0.7796 | 0.5901 |
| 27 | 365.6 | 0.7914 | 0.5622 |
| 28 | 379.1 | 0.7812 | 0.5803 |
| 29 | 392.6 | 0.7932 | 0.5491 |
| 30 | 406.1 | 0.7952 | 0.5489 |
| 31 | 419.5 | 0.7958 | 0.5424 |
| 32 | 433.0 | 0.7982 | 0.5343 |
| 33 | 446.4 | 0.8036 | 0.5220 |
| 34 | 460.1 | 0.7958 | 0.5367 |
| 35 | 473.5 | 0.8052 | 0.5199 |
| 36 | 486.7 | 0.7966 | 0.5416 |
| 37 | 499.9 | 0.8050 | 0.5168 |
| 38 | 513.1 | 0.8156 | 0.5079 |
| 39 | 527.2 | 0.8062 | 0.5134 |
| 40 | 540.9 | 0.8154 | 0.5058 |
| 41 | 554.8 | 0.8062 | 0.5108 |
| 42 | 568.3 | 0.8194 | 0.4831 |
| 43 | 582.0 | 0.8064 | 0.5158 |
| 44 | 595.7 | 0.8080 | 0.5074 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 45 | 0.60 | 0.00 | 2.66 | 0.59 | 3.86 | 9.64 |
| c1 | 44 | 1.19 | 0.00 | 2.00 | 1.17 | 4.38 | 9.10 |
| c2 | 44 | 2.91 | 0.00 | 2.22 | 2.89 | 8.02 | 5.44 |
| c3 | 44 | 5.80 | 0.00 | 1.81 | 5.77 | 13.38 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.20 | 106 | 78.29 |
| c1 | 1.0 | 0.90 | 80 | 79.24 |
| c2 | 1.0 | 1.00 | 89 | 79.71 |
| c3 | 1.0 | 0.81 | 72 | 78.57 |

Round time: {'median': 13.391, 'min': 13.158, 'max': 15.4}; aggregation: {'median': 0.0593, 'total': 2.574}
Predicted healthy round (emu/runlength.py): 13.914 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 180, 'accepted': 177, 'commits': 44, 'leaves': 3}
- traffic: sent 1197.8 MB, received 1177.8 MB
- peak memory (MB): clients {'c0': 376.5, 'c1': 342.8, 'c2': 333.8, 'c3': 331.2}, server 551.3
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.67 cores, max 2.739; top claude-desktop 0.22, Isolated Web Co 0.148, cinnamon 0.113, Xorg 0.072, firefox-bin 0.052

Warnings:
- exactly as many physical cores as clients: server and OS share client cores' SMT siblings (or the clients' cores, if no SMT)
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
