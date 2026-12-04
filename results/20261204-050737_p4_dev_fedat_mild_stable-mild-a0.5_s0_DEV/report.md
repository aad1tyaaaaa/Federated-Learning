# Run 20261204-050737_p4_dev_fedat_mild_stable-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 145; wall clock: 604.1 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.183 | 94.58/94.7 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.215 | 46.49/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.224 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.241 | 8.79/8.73 |

## Metrics (fl/metrics.py)

- strategy: fedat; accuracy-time area 0.5415 over a 600.0 s budget; final accuracy 0.7260
- time to target 0.7: 476.1 s
- accepted updates per client: {'0': 123, '1': 123, '2': 24, '3': 24}
- traffic: down 1982.9 MB (method extras 0.0), up 1956.3 MB (extras 0.0)
- staleness of accepted updates (versions): mean 0.752, p50 0, p95 5, max 6; per client: c0 mean 0.163 / p95 1 / max 1 (n=123), c1 mean 0.187 / p95 1 / max 1 (n=123), c2 mean 2.375 / p95 3 / max 3 (n=24), c3 mean 5.042 / p95 6 / max 6 (n=24)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 90.5 ms = 1.029x (1.0x), c1 85.4 ms = 0.971x (1.0x), c2 228.48 ms = 2.598x (2.0x), c3 488.56 ms = 5.555x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 51.9 | 0.1654 | 2.2985 |
| 3 | 61.1 | 0.1654 | 2.2985 |
| 6 | 70.2 | 0.2020 | 2.1431 |
| 8 | 79.2 | 0.2170 | 2.1318 |
| 10 | 88.4 | 0.2182 | 2.1422 |
| 13 | 97.5 | 0.3654 | 1.8004 |
| 15 | 106.8 | 0.4070 | 1.7392 |
| 17 | 115.7 | 0.3918 | 1.7746 |
| 20 | 124.8 | 0.4442 | 1.4898 |
| 22 | 133.9 | 0.4942 | 1.4946 |
| 25 | 142.9 | 0.4774 | 1.4216 |
| 27 | 151.9 | 0.4952 | 1.4124 |
| 29 | 160.8 | 0.4838 | 1.4296 |
| 32 | 169.7 | 0.4834 | 1.3109 |
| 34 | 178.7 | 0.4984 | 1.3136 |
| 36 | 187.6 | 0.4932 | 1.3237 |
| 39 | 196.6 | 0.5212 | 1.2457 |
| 41 | 205.6 | 0.5174 | 1.2601 |
| 44 | 214.4 | 0.5654 | 1.1567 |
| 46 | 223.5 | 0.5566 | 1.1670 |
| 48 | 232.5 | 0.5478 | 1.1674 |
| 51 | 241.3 | 0.5244 | 1.2037 |
| 53 | 250.5 | 0.5070 | 1.2122 |
| 55 | 259.4 | 0.5208 | 1.2178 |
| 58 | 268.5 | 0.6096 | 1.1033 |
| 60 | 277.5 | 0.6112 | 1.1047 |
| 63 | 286.2 | 0.6026 | 1.0068 |
| 65 | 295.2 | 0.6066 | 0.9911 |
| 67 | 304.1 | 0.6018 | 1.0114 |
| 70 | 313.0 | 0.6106 | 0.9977 |
| 72 | 322.1 | 0.6104 | 0.9990 |
| 74 | 331.1 | 0.6110 | 1.0030 |
| 77 | 340.2 | 0.6230 | 0.9385 |
| 79 | 349.2 | 0.6246 | 0.9460 |
| 82 | 358.1 | 0.6292 | 0.9436 |
| 84 | 367.2 | 0.6356 | 0.9281 |
| 86 | 376.3 | 0.6260 | 0.9455 |
| 89 | 385.2 | 0.6894 | 0.8474 |
| 91 | 394.4 | 0.6934 | 0.8336 |
| 93 | 403.6 | 0.6926 | 0.8400 |
| 96 | 412.7 | 0.6916 | 0.8313 |
| 98 | 421.7 | 0.6886 | 0.8308 |
| 101 | 430.6 | 0.6944 | 0.8125 |
| 103 | 439.7 | 0.6936 | 0.8135 |
| 105 | 448.8 | 0.6914 | 0.8177 |
| 108 | 457.7 | 0.6708 | 0.8510 |
| 110 | 466.7 | 0.6630 | 0.8595 |
| 113 | 476.1 | 0.7268 | 0.7390 |
| 115 | 484.7 | 0.7238 | 0.7499 |
| 117 | 493.7 | 0.7226 | 0.7524 |
| 120 | 502.7 | 0.6924 | 0.8144 |
| 122 | 512.0 | 0.6974 | 0.8048 |
| 124 | 520.8 | 0.6978 | 0.8087 |
| 127 | 529.8 | 0.7272 | 0.7217 |
| 129 | 538.7 | 0.7246 | 0.7292 |
| 132 | 547.6 | 0.7386 | 0.7152 |
| 134 | 556.6 | 0.7364 | 0.7199 |
| 136 | 565.7 | 0.7332 | 0.7217 |
| 139 | 574.8 | 0.7398 | 0.7017 |
| 141 | 583.9 | 0.7358 | 0.7127 |
| 143 | 592.7 | 0.7392 | 0.6993 |
| 145 | 597.4 | 0.7260 | 0.7359 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 123 | 0.59 | 0.00 | 2.26 | 0.59 | 3.44 | 1.11 |
| c1 | 123 | 1.15 | 0.00 | 2.13 | 1.15 | 4.45 | 0.07 |
| c2 | 24 | 2.89 | 0.00 | 5.71 | 2.90 | 11.54 | 12.34 |
| c3 | 24 | 5.78 | 0.00 | 12.21 | 5.81 | 23.82 | 0.07 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 91 | 78.85 |
| c1 | 1.0 | 0.94 | 85 | 79.09 |
| c2 | 2.0 | 2.52 | 228 | 158.56 |
| c3 | 4.0 | 5.40 | 489 | 327.11 |

Round time: None; aggregation: {'median': 0.0611, 'total': 9.044}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 298, 'accepted': 294, 'profiling_updates': 4, 'commits': 145, 'eval_skipped': 144, 'leaves': 4}
- traffic: sent 1982.9 MB, received 1956.3 MB
- peak memory (MB): clients {'c0': 326.3, 'c1': 324.6, 'c2': 324.1, 'c3': 326.9}, server 566.0
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.397 cores, max 0.879; top claude-desktop 0.2, cinnamon 0.078, Xorg 0.069, mintreport-tray 0.012, claude 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
