# Run 20261204-171727_p5_dev_fedbuff_moderate_moderate-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=moderate, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 86; wall clock: 601.2 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms±1.25 loss 1.0% 100Mbit] down[5ms±1.25 loss 1.0% 100Mbit] | 10.275 | 40.71/19.22 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms±2.5 loss 1.0% 50Mbit] down[10ms±2.5 loss 1.0% 50Mbit] | 18.935 | 20.79/10.13 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms±5.0 loss 1.0% 20Mbit] down[20ms±5.0 loss 1.0% 20Mbit] | 39.378 | 5.54/7.34 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms±10.0 loss 1.0% 10Mbit] down[40ms±10.0 loss 1.0% 10Mbit] | 83.14 | 1.36/2.1 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.7002 over a 600.0 s budget; final accuracy 0.8124
- time to target 0.7: 167.7 s
- accepted updates per client: {'0': 92, '1': 51, '2': 20, '3': 10}
- traffic: down 1171.1 MB (method extras 0.0), up 1151.2 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.462, p50 1, p95 7, max 9; per client: c0 mean 0.435 / p95 1 / max 2 (n=92), c1 mean 1.176 / p95 2 / max 3 (n=51), c2 mean 3.65 / p95 4 / max 5 (n=20), c3 mean 8.0 / p95 9 / max 9 (n=10)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 76.08 ms = 1.02x (1.0x), c1 73.05 ms = 0.98x (1.0x), c2 192.55 ms = 2.582x (2.0x), c3 420.65 ms = 5.641x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 10.4 | 0.4134 | 1.9418 |
| 2 | 19.3 | 0.3890 | 1.7410 |
| 3 | 26.0 | 0.3134 | 2.4354 |
| 4 | 32.8 | 0.3890 | 1.5910 |
| 5 | 41.5 | 0.5206 | 1.3334 |
| 6 | 50.2 | 0.5844 | 1.1681 |
| 7 | 57.8 | 0.4988 | 1.2658 |
| 8 | 64.9 | 0.5228 | 1.1510 |
| 9 | 71.6 | 0.5986 | 1.0871 |
| 10 | 76.8 | 0.6116 | 1.2117 |
| 12 | 86.4 | 0.6594 | 0.8999 |
| 13 | 94.1 | 0.6806 | 0.8298 |
| 14 | 103.3 | 0.6650 | 0.9307 |
| 15 | 111.5 | 0.6614 | 0.9215 |
| 16 | 114.7 | 0.6938 | 0.7871 |
| 17 | 122.4 | 0.6594 | 0.8789 |
| 18 | 129.8 | 0.6586 | 0.9207 |
| 19 | 136.9 | 0.6892 | 0.9272 |
| 21 | 146.4 | 0.6936 | 0.7694 |
| 22 | 154.7 | 0.6910 | 0.8166 |
| 23 | 162.7 | 0.6718 | 0.9375 |
| 24 | 167.7 | 0.7086 | 0.8158 |
| 25 | 174.1 | 0.6992 | 0.7525 |
| 26 | 182.9 | 0.6920 | 0.8460 |
| 28 | 191.0 | 0.7410 | 0.7503 |
| 29 | 198.5 | 0.7186 | 0.6936 |
| 30 | 205.6 | 0.7406 | 0.7476 |
| 31 | 213.8 | 0.7244 | 0.7702 |
| 32 | 219.7 | 0.7066 | 0.7708 |
| 33 | 230.0 | 0.7054 | 0.7666 |
| 34 | 231.9 | 0.7464 | 0.6735 |
| 35 | 241.8 | 0.6850 | 0.9258 |
| 36 | 246.2 | 0.7422 | 0.7289 |
| 37 | 253.6 | 0.7060 | 0.8966 |
| 38 | 259.0 | 0.7654 | 0.6335 |
| 39 | 266.5 | 0.7424 | 0.7594 |
| 40 | 274.0 | 0.7220 | 0.7785 |
| 41 | 282.6 | 0.7532 | 0.7430 |
| 42 | 290.0 | 0.7614 | 0.6393 |
| 43 | 296.4 | 0.7512 | 0.7110 |
| 44 | 301.3 | 0.7716 | 0.6215 |
| 45 | 307.4 | 0.7500 | 0.7397 |
| 46 | 314.1 | 0.7574 | 0.6713 |
| 47 | 319.2 | 0.7440 | 0.7201 |
| 48 | 327.9 | 0.7776 | 0.6104 |
| 49 | 337.3 | 0.7406 | 0.8055 |
| 50 | 344.6 | 0.7628 | 0.6898 |
| 51 | 349.8 | 0.7496 | 0.7194 |
| 52 | 355.7 | 0.7244 | 0.8384 |
| 53 | 361.2 | 0.7778 | 0.6215 |
| 54 | 370.4 | 0.7554 | 0.6398 |
| 55 | 378.5 | 0.7698 | 0.6107 |
| 56 | 384.4 | 0.6812 | 0.9278 |
| 57 | 390.2 | 0.7426 | 0.7134 |
| 58 | 399.1 | 0.7638 | 0.6096 |
| 59 | 407.0 | 0.7910 | 0.5792 |
| 61 | 415.8 | 0.7882 | 0.5809 |
| 62 | 427.0 | 0.7910 | 0.6140 |
| 63 | 433.4 | 0.7218 | 0.8604 |
| 64 | 438.3 | 0.6900 | 0.8688 |
| 65 | 444.1 | 0.7696 | 0.6200 |
| 66 | 455.5 | 0.7766 | 0.5836 |
| 67 | 462.2 | 0.7736 | 0.6312 |
| 69 | 470.1 | 0.8014 | 0.5291 |
| 70 | 480.4 | 0.7614 | 0.6892 |
| 71 | 487.1 | 0.7810 | 0.6181 |
| 72 | 493.2 | 0.7636 | 0.6567 |
| 73 | 499.9 | 0.7914 | 0.5670 |
| 74 | 512.3 | 0.7646 | 0.6467 |
| 75 | 520.3 | 0.8078 | 0.5209 |
| 77 | 528.6 | 0.8006 | 0.5438 |
| 78 | 541.0 | 0.7494 | 0.7904 |
| 79 | 546.6 | 0.7780 | 0.6510 |
| 80 | 553.0 | 0.7384 | 0.7644 |
| 81 | 559.5 | 0.7918 | 0.5684 |
| 82 | 568.1 | 0.7472 | 0.6605 |
| 83 | 580.4 | 0.7648 | 0.6097 |
| 85 | 586.9 | 0.7994 | 0.5438 |
| 86 | 595.5 | 0.8124 | 0.5267 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 92 | 1.95 | 0.00 | 1.90 | 2.32 | 6.34 | 0.04 |
| c1 | 51 | 5.27 | 0.00 | 1.83 | 5.22 | 12.82 | 0.04 |
| c2 | 20 | 11.62 | 0.00 | 4.81 | 11.99 | 28.89 | 0.04 |
| c3 | 10 | 23.59 | 0.00 | 10.52 | 24.00 | 56.28 | 0.04 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 76 | 78.85 |
| c1 | 1.0 | 0.96 | 73 | 79.09 |
| c2 | 2.0 | 2.53 | 193 | 158.56 |
| c3 | 4.0 | 5.53 | 421 | 327.11 |

Round time: None; aggregation: {'median': 0.0232, 'total': 1.96}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 177, 'accepted': 173, 'commits': 86, 'eval_skipped': 78, 'leaves': 2}
- traffic: sent 1171.1 MB, received 1151.2 MB
- peak memory (MB): clients {'c0': 320.0, 'c1': 322.8, 'c2': 316.9}, server 571.1
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.4 cores, max 1.021; top claude-desktop 0.205, cinnamon 0.074, Xorg 0.062, claude 0.023, mintreport-tray 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
