# Run 20261204-041639_p4_check_fedat_stable-severe-a0.5_s0_CHECK

- label: **CHECK**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 4; wall clock: 121.1 s
- git: baa6ab7002 dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.21 | 94.4/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.221 | 46.84/46.83 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.23 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.22 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedat; accuracy-time area 0.1654 over a 120.0 s budget; final accuracy 0.1654
- time to target 0.7: not reached (censored)
- accepted updates per client: {'0': 6, '1': 5, '2': 2, '3': 1}
- traffic: down 106.5 MB (method extras 0.0), up 93.2 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.143, p50 0, p95 2, max 2; per client: c0 mean 0.0 / p95 0 / max 0 (n=6), c1 mean 0.0 / p95 0 / max 0 (n=5), c2 mean 1.0 / p95 2 / max 2 (n=2), c3 mean 0.0 / p95 0 / max 0 (n=1)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 83.03 ms = 1.0x (1.0x), c1 235.11 ms = 2.832x (2.0x), c2 959.42 ms = 11.555x (4.0x), c3 2860.17 ms = 34.447x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 92.2 | 0.1654 | 2.2985 |
| 2 | 100.6 | 0.1654 | 2.2985 |
| 3 | 107.6 | 0.1654 | 2.2985 |
| 4 | 114.4 | 0.1654 | 2.2985 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 6 | 0.59 | 0.00 | 2.08 | 0.59 | 3.27 | 5.07 |
| c1 | 5 | 1.19 | 0.00 | 5.88 | 1.18 | 8.29 | 0.06 |
| c2 | 2 | 2.96 | 0.00 | 23.98 | 2.94 | 29.92 | 45.01 |
| c3 | 1 | 5.97 | 0.09 | 71.50 | 5.97 | 83.54 | 0.01 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 83 | 72.85 |
| c1 | 2.0 | 2.83 | 235 | 140.84 |
| c2 | 4.0 | 11.55 | 959 | 293.94 |
| c3 | 8.0 | 34.44 | 2860 | 579.97 |

Round time: None; aggregation: {'median': 0.0519, 'total': 0.208}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 16, 'accepted': 14, 'profiling_updates': 4, 'commits': 4, 'eval_skipped': 3, 'leaves': 3}
- traffic: sent 106.5 MB, received 93.2 MB
- peak memory (MB): clients {'c0': 320.3, 'c1': 323.8, 'c2': 316.1, 'c3': 312.3}, server 509.1
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.475 cores, max 0.739; top claude-desktop 0.242, cinnamon 0.093, Xorg 0.078, mintreport-tray 0.018, claude 0.013

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
