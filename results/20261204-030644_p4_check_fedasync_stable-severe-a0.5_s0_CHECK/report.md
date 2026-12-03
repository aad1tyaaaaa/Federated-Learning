# Run 20261204-030644_p4_check_fedasync_stable-severe-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 41; wall clock: 93.6 s
- git: 8f3c6aa0b4 dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.195 | 94.52/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.217 | 46.82/46.82 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.257 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.222 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedasync; accuracy-time area 0.4580 over a 90.0 s budget; final accuracy 0.6448
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 24, '1': 12, '2': 4, '3': 1}
- traffic: down 299.4 MB (method extras 0.0), up 272.8 MB (extras 0.0)
- staleness of accepted updates (versions): mean 2.488, p50 1, p95 9, max 25; per client: c0 mean 0.708 / p95 1 / max 3 (n=24), c1 mean 2.333 / p95 4 / max 4 (n=12), c2 mean 8.0 / p95 9 / max 9 (n=4), c3 mean 25.0 / p95 25 / max 25 (n=1)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 86.5 ms = 1.0x (1.0x), c1 178.9 ms = 2.068x (2.0x), c2 433.28 ms = 5.009x (4.0x), c3 1863.73 ms = 21.545x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.8 | 0.2692 | 2.2076 |
| 4 | 14.5 | 0.3066 | 1.9578 |
| 7 | 21.3 | 0.4366 | 1.8402 |
| 12 | 31.4 | 0.3580 | 1.8964 |
| 16 | 38.1 | 0.4834 | 1.2973 |
| 20 | 45.1 | 0.5742 | 1.1057 |
| 24 | 55.0 | 0.5100 | 1.2329 |
| 30 | 65.0 | 0.4680 | 1.3544 |
| 34 | 72.7 | 0.6618 | 0.9233 |
| 38 | 79.6 | 0.6576 | 0.8866 |
| 41 | 87.3 | 0.6448 | 0.9421 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 24 | 0.59 | 0.00 | 2.16 | 0.59 | 3.36 | 0.03 |
| c1 | 12 | 1.18 | 0.01 | 4.47 | 1.18 | 6.85 | 0.03 |
| c2 | 4 | 2.90 | 0.01 | 10.83 | 2.88 | 16.62 | 0.03 |
| c3 | 1 | 5.88 | 0.01 | 46.59 | 5.88 | 58.36 | 0.02 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 87 | 72.85 |
| c1 | 2.0 | 2.07 | 179 | 140.84 |
| c2 | 4.0 | 5.01 | 433 | 293.94 |
| c3 | 8.0 | 21.54 | 1864 | 579.97 |

Round time: None; aggregation: {'median': 0.0266, 'total': 1.062}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 45, 'accepted': 41, 'commits': 41, 'eval_skipped': 40, 'leaves': 4}
- traffic: sent 299.4 MB, received 272.8 MB
- peak memory (MB): clients {'c0': 380.9, 'c1': 343.3, 'c2': 334.4, 'c3': 324.7}, server 546.3
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.382 cores, max 0.445; top claude-desktop 0.185, cinnamon 0.075, Xorg 0.064, claude 0.017, mintreport-tray 0.013

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
