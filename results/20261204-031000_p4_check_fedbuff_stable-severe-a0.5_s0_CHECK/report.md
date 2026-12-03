# Run 20261204-031000_p4_check_fedbuff_stable-severe-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 23; wall clock: 93.6 s
- git: 8f3c6aa0b4 dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.198 | 94.39/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.225 | 46.84/46.82 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.245 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.228 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.5059 over a 90.0 s budget; final accuracy 0.6874
- time to target 0.7: 85.2 s
- accepted updates per client: {'0': 26, '1': 13, '2': 5, '3': 2}
- traffic: down 332.7 MB (method extras 0.0), up 306.1 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.391, p50 1, p95 4, max 12; per client: c0 mean 0.346 / p95 1 / max 1 (n=26), c1 mean 1.308 / p95 2 / max 2 (n=13), c2 mean 3.6 / p95 4 / max 4 (n=5), c3 mean 10.0 / p95 12 / max 12 (n=2)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 77.14 ms = 1.0x (1.0x), c1 164.76 ms = 2.136x (2.0x), c2 386.81 ms = 5.014x (4.0x), c3 1225.82 ms = 15.891x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 8.5 | 0.2638 | 2.7790 |
| 3 | 17.7 | 0.4338 | 1.5934 |
| 5 | 24.4 | 0.4242 | 1.3854 |
| 7 | 32.9 | 0.5460 | 1.2121 |
| 9 | 40.2 | 0.5904 | 1.1235 |
| 11 | 49.5 | 0.6270 | 0.9618 |
| 14 | 56.0 | 0.5810 | 1.1053 |
| 16 | 65.3 | 0.6154 | 1.0635 |
| 19 | 75.3 | 0.6774 | 0.8418 |
| 22 | 85.2 | 0.7100 | 0.7392 |
| 23 | 88.4 | 0.6874 | 0.8254 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 26 | 0.59 | 0.00 | 1.93 | 0.59 | 3.13 | 0.04 |
| c1 | 13 | 1.17 | 0.01 | 4.12 | 1.18 | 6.48 | 0.03 |
| c2 | 5 | 2.90 | 0.00 | 9.67 | 2.89 | 15.46 | 0.05 |
| c3 | 2 | 5.88 | 0.00 | 30.64 | 5.82 | 42.36 | 0.04 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 77 | 72.85 |
| c1 | 2.0 | 2.14 | 165 | 140.84 |
| c2 | 4.0 | 5.01 | 387 | 293.94 |
| c3 | 8.0 | 15.89 | 1226 | 579.97 |

Round time: None; aggregation: {'median': 0.0219, 'total': 0.501}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 50, 'accepted': 46, 'commits': 23, 'eval_skipped': 23, 'leaves': 4}
- traffic: sent 332.7 MB, received 306.1 MB
- peak memory (MB): clients {'c0': 321.8, 'c1': 325.4, 'c2': 315.5, 'c3': 309.6}, server 555.5
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.385 cores, max 0.622; top claude-desktop 0.201, cinnamon 0.075, Xorg 0.064, claude 0.013, mintreport-tray 0.009

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
