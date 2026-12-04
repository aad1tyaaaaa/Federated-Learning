# Run 20261204-162853_p5_dev_add_moderate_moderate-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=moderate, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 101; wall clock: 606.3 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms±1.25 loss 1.0% 100Mbit] down[5ms±1.25 loss 1.0% 100Mbit] | 10.242 | 44.9/39.49 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms±2.5 loss 1.0% 50Mbit] down[10ms±2.5 loss 1.0% 50Mbit] | 18.612 | 19.44/10.48 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms±5.0 loss 1.0% 20Mbit] down[20ms±5.0 loss 1.0% 20Mbit] | 38.338 | 6.89/10.13 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms±10.0 loss 1.0% 10Mbit] down[40ms±10.0 loss 1.0% 10Mbit] | 84.983 | 4.1/3.14 |

## Metrics (fl/metrics.py)

- strategy: add; accuracy-time area 0.5858 over a 600.0 s budget; final accuracy 0.6822
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 101}
- traffic: down 678.8 MB (method extras 0.0), up 672.1 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.0, p50 0, p95 0, max 0; per client: c0 mean 0.0 / p95 0 / max 0 (n=101)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 74.04 ms = 1.0x (1.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.0 | 0.3022 | 2.8253 |
| 2 | 10.5 | 0.2632 | 2.8251 |
| 3 | 16.8 | 0.3548 | 2.5193 |
| 4 | 24.8 | 0.3278 | 2.8344 |
| 5 | 31.6 | 0.4524 | 2.4632 |
| 6 | 39.4 | 0.4626 | 2.1702 |
| 7 | 47.5 | 0.4298 | 2.2530 |
| 8 | 55.0 | 0.4644 | 1.9962 |
| 9 | 62.8 | 0.3714 | 2.7003 |
| 10 | 68.6 | 0.4850 | 1.9758 |
| 11 | 74.8 | 0.4440 | 1.9983 |
| 12 | 82.4 | 0.4776 | 2.0602 |
| 13 | 89.0 | 0.4612 | 1.9864 |
| 14 | 96.6 | 0.4838 | 2.3198 |
| 15 | 104.0 | 0.4624 | 1.8890 |
| 16 | 110.7 | 0.5044 | 1.9280 |
| 17 | 117.6 | 0.4716 | 1.9852 |
| 18 | 124.7 | 0.5128 | 1.9524 |
| 19 | 131.9 | 0.5374 | 2.0369 |
| 20 | 138.8 | 0.5602 | 1.7649 |
| 21 | 145.6 | 0.5004 | 1.9627 |
| 22 | 153.0 | 0.5910 | 1.6887 |
| 23 | 159.1 | 0.5408 | 1.7726 |
| 24 | 165.4 | 0.5014 | 2.1071 |
| 25 | 170.8 | 0.5578 | 1.9163 |
| 26 | 178.1 | 0.5728 | 1.8484 |
| 27 | 186.2 | 0.5926 | 1.7188 |
| 28 | 191.8 | 0.5684 | 1.8860 |
| 29 | 196.9 | 0.5908 | 1.7210 |
| 30 | 202.5 | 0.5936 | 1.6374 |
| 31 | 208.5 | 0.6436 | 1.4669 |
| 33 | 218.1 | 0.6244 | 1.5423 |
| 34 | 224.0 | 0.6022 | 1.8127 |
| 35 | 229.4 | 0.6154 | 1.8052 |
| 36 | 235.7 | 0.5836 | 1.7484 |
| 38 | 245.0 | 0.5840 | 1.6834 |
| 40 | 253.9 | 0.6596 | 1.4387 |
| 41 | 259.8 | 0.6444 | 1.5054 |
| 42 | 265.1 | 0.6248 | 1.5977 |
| 43 | 271.1 | 0.6500 | 1.4053 |
| 44 | 276.4 | 0.6456 | 1.5090 |
| 45 | 281.7 | 0.6022 | 1.6866 |
| 46 | 286.7 | 0.5952 | 1.7214 |
| 47 | 291.8 | 0.6438 | 1.6396 |
| 48 | 297.8 | 0.6492 | 1.6146 |
| 49 | 303.8 | 0.5994 | 1.7688 |
| 50 | 309.0 | 0.6242 | 1.6512 |
| 51 | 314.0 | 0.6166 | 1.8080 |
| 53 | 323.3 | 0.6196 | 1.7880 |
| 54 | 329.7 | 0.6356 | 1.5702 |
| 56 | 339.5 | 0.6580 | 1.4783 |
| 57 | 345.8 | 0.6462 | 1.6344 |
| 58 | 351.6 | 0.6182 | 1.6576 |
| 59 | 357.5 | 0.6486 | 1.4327 |
| 60 | 363.9 | 0.5890 | 1.8570 |
| 61 | 369.6 | 0.6464 | 1.5057 |
| 62 | 374.1 | 0.6390 | 1.5985 |
| 63 | 379.9 | 0.6300 | 1.6413 |
| 64 | 385.7 | 0.6222 | 1.8115 |
| 66 | 395.3 | 0.6522 | 1.4493 |
| 68 | 405.2 | 0.6772 | 1.4367 |
| 70 | 415.0 | 0.6468 | 1.5952 |
| 71 | 420.9 | 0.6690 | 1.4569 |
| 72 | 427.1 | 0.6728 | 1.3013 |
| 73 | 433.9 | 0.6830 | 1.4018 |
| 74 | 439.7 | 0.6216 | 1.7297 |
| 75 | 445.1 | 0.6382 | 1.6418 |
| 76 | 451.0 | 0.6736 | 1.5695 |
| 77 | 457.1 | 0.6652 | 1.5905 |
| 78 | 462.7 | 0.6722 | 1.5239 |
| 79 | 468.8 | 0.6654 | 1.4564 |
| 80 | 474.1 | 0.6612 | 1.4156 |
| 81 | 480.7 | 0.6750 | 1.2967 |
| 82 | 486.2 | 0.6748 | 1.4398 |
| 84 | 496.2 | 0.6634 | 1.5200 |
| 85 | 502.8 | 0.6452 | 1.7502 |
| 86 | 509.3 | 0.6716 | 1.4870 |
| 88 | 518.9 | 0.6630 | 1.5411 |
| 89 | 525.1 | 0.6452 | 1.5955 |
| 90 | 532.0 | 0.6748 | 1.4920 |
| 91 | 537.8 | 0.6754 | 1.5882 |
| 92 | 544.4 | 0.6522 | 1.6036 |
| 93 | 550.6 | 0.6852 | 1.4767 |
| 94 | 557.0 | 0.6552 | 1.5642 |
| 95 | 564.9 | 0.6772 | 1.4626 |
| 96 | 572.3 | 0.6778 | 1.4212 |
| 97 | 578.1 | 0.6862 | 1.4622 |
| 98 | 583.7 | 0.6788 | 1.5784 |
| 99 | 589.4 | 0.6694 | 1.5038 |
| 100 | 593.9 | 0.6798 | 1.5067 |
| 101 | 599.5 | 0.6822 | 1.5025 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 101 | 1.70 | 0.00 | 1.85 | 1.96 | 5.86 | 0.02 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 74 | 78.85 |

Round time: {'median': 5.863, 'min': 3.824, 'max': 8.123}; aggregation: {'median': 0.0181, 'total': 2.038}
Predicted healthy round (emu/runlength.py): 68.795 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 102, 'accepted': 101, 'commits': 101, 'eval_skipped': 101, 'leaves': 4}
- traffic: sent 678.8 MB, received 672.1 MB
- peak memory (MB): clients {'c0': 373.7, 'c1': 196.2, 'c2': 193.9, 'c3': 189.6}, server 539.5
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.425 cores, max 1.001; top claude-desktop 0.177, cinnamon 0.067, Xorg 0.055, Isolated Web Co 0.039, claude 0.023

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
