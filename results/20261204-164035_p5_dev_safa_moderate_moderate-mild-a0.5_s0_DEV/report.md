# Run 20261204-164035_p5_dev_safa_moderate_moderate-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=moderate, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 19; wall clock: 601.0 s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms±1.25 loss 1.0% 100Mbit] down[5ms±1.25 loss 1.0% 100Mbit] | 10.029 | 43.53/35.99 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms±2.5 loss 1.0% 50Mbit] down[10ms±2.5 loss 1.0% 50Mbit] | 18.578 | 20.15/19.92 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms±5.0 loss 1.0% 20Mbit] down[20ms±5.0 loss 1.0% 20Mbit] | 40.654 | 5.18/10.49 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms±10.0 loss 1.0% 10Mbit] down[40ms±10.0 loss 1.0% 10Mbit] | 84.462 | 4.76/7.34 |

## Metrics (fl/metrics.py)

- strategy: safa; accuracy-time area 0.5723 over a 600.0 s budget; final accuracy 0.7178
- time to target 0.7: 575.3 s
- accepted updates per client: {'0': 20, '1': 19, '2': 9, '3': 9}
- traffic: down 399.3 MB (method extras 0.0), up 379.3 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.316, p50 0, p95 1, max 1; per client: c0 mean 0.0 / p95 0 / max 0 (n=20), c1 mean 0.0 / p95 0 / max 0 (n=19), c2 mean 1.0 / p95 1 / max 1 (n=9), c3 mean 1.0 / p95 1 / max 1 (n=9)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 72.28 ms = 1.003x (1.0x), c1 71.92 ms = 0.997x (1.0x), c2 267.6 ms = 3.712x (2.0x), c3 591.32 ms = 8.202x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 14.4 | 0.4004 | 2.1530 |
| 2 | 84.5 | 0.3270 | 1.9621 |
| 3 | 99.8 | 0.4680 | 1.6625 |
| 4 | 139.6 | 0.4536 | 1.4985 |
| 5 | 153.2 | 0.5044 | 1.3953 |
| 6 | 200.9 | 0.4854 | 1.3138 |
| 7 | 217.6 | 0.5160 | 1.2093 |
| 8 | 257.6 | 0.5970 | 1.1033 |
| 9 | 274.0 | 0.6446 | 1.0172 |
| 10 | 317.3 | 0.6314 | 0.9774 |
| 11 | 332.1 | 0.6624 | 0.9285 |
| 12 | 383.1 | 0.6834 | 0.8905 |
| 13 | 399.4 | 0.6748 | 0.8714 |
| 14 | 446.4 | 0.6670 | 0.8522 |
| 15 | 460.6 | 0.6944 | 0.8309 |
| 16 | 516.8 | 0.6860 | 0.8071 |
| 17 | 529.5 | 0.6906 | 0.7994 |
| 18 | 575.3 | 0.7210 | 0.7937 |
| 19 | 590.3 | 0.7178 | 0.7731 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 20 | 2.98 | 0.00 | 1.81 | 2.53 | 7.76 | 10.85 |
| c1 | 19 | 6.50 | 0.00 | 1.80 | 6.24 | 14.79 | 0.08 |
| c2 | 9 | 12.12 | 0.00 | 6.69 | 11.91 | 31.79 | 33.39 |
| c3 | 9 | 23.78 | 0.01 | 14.78 | 23.82 | 61.25 | 0.06 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 72 | 78.85 |
| c1 | 1.0 | 1.00 | 72 | 79.09 |
| c2 | 2.0 | 3.70 | 268 | 158.56 |
| c3 | 4.0 | 8.18 | 591 | 327.11 |

Round time: {'median': 16.708, 'min': 12.697, 'max': 70.089}; aggregation: {'median': 0.0572, 'total': 1.046}
Predicted healthy round (emu/runlength.py): 68.795 s

## Counters and memory

- counters: {'joins': 4, 'dispatched': 60, 'accepted': 57, 'commits': 19, 'leaves': 2}
- traffic: sent 399.3 MB, received 379.3 MB
- peak memory (MB): clients {'c0': 317.6, 'c1': 330.4, 'c2': 323.1, 'c3': 326.9}, server 536.3
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.991 cores, max 4.917; top firefox-bin 0.237, claude-desktop 0.172, Isolated Web Co 0.169, cinnamon 0.112, WebExtensions 0.091

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
