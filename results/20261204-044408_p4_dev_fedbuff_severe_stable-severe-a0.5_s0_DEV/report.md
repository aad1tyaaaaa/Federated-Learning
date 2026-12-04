# Run 20261204-044408_p4_dev_fedbuff_severe_stable-severe-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 161; wall clock: 604.5 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.212 | 94.61/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.214 | 46.83/46.83 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.239 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.246 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.7414 over a 600.0 s budget; final accuracy 0.8336
- time to target 0.7: 96.8 s
- accepted updates per client: {'0': 176, '1': 91, '2': 37, '3': 19}
- traffic: down 2175.9 MB (method extras 0.0), up 2149.3 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.486, p50 1, p95 7, max 12; per client: c0 mean 0.409 / p95 1 / max 1 (n=176), c1 mean 1.253 / p95 2 / max 2 (n=91), c2 mean 3.757 / p95 5 / max 5 (n=37), c3 mean 8.158 / p95 12 / max 12 (n=19)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 77.36 ms = 1.0x (1.0x), c1 165.09 ms = 2.134x (2.0x), c2 398.91 ms = 5.157x (4.0x), c3 752.13 ms = 9.723x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 8.5 | 0.2638 | 2.7790 |
| 3 | 17.9 | 0.3738 | 2.4516 |
| 5 | 25.2 | 0.5224 | 1.3035 |
| 7 | 32.5 | 0.5630 | 1.2179 |
| 9 | 41.4 | 0.5804 | 1.1230 |
| 11 | 49.9 | 0.6374 | 0.9603 |
| 14 | 57.4 | 0.6294 | 1.0005 |
| 15 | 62.6 | 0.6570 | 0.9517 |
| 17 | 70.6 | 0.6876 | 0.8289 |
| 19 | 79.3 | 0.6856 | 0.8833 |
| 22 | 89.4 | 0.6870 | 0.8175 |
| 24 | 96.8 | 0.7152 | 0.8080 |
| 26 | 104.1 | 0.7310 | 0.7611 |
| 28 | 112.3 | 0.6802 | 0.8597 |
| 31 | 122.4 | 0.7164 | 0.7332 |
| 33 | 130.0 | 0.7392 | 0.7244 |
| 35 | 137.3 | 0.7132 | 0.7461 |
| 37 | 144.5 | 0.7728 | 0.6289 |
| 39 | 151.7 | 0.7376 | 0.7074 |
| 41 | 161.0 | 0.7018 | 0.8017 |
| 43 | 167.3 | 0.7560 | 0.6753 |
| 45 | 174.0 | 0.7620 | 0.7069 |
| 48 | 183.6 | 0.7398 | 0.7724 |
| 50 | 192.8 | 0.7428 | 0.7904 |
| 53 | 202.2 | 0.7802 | 0.6090 |
| 55 | 208.5 | 0.7858 | 0.5913 |
| 57 | 214.9 | 0.7716 | 0.6516 |
| 59 | 224.4 | 0.7414 | 0.7600 |
| 61 | 231.6 | 0.7780 | 0.5951 |
| 63 | 238.8 | 0.7734 | 0.6580 |
| 65 | 246.1 | 0.7760 | 0.6057 |
| 67 | 253.4 | 0.7938 | 0.5473 |
| 69 | 260.6 | 0.7928 | 0.5541 |
| 71 | 266.8 | 0.7824 | 0.6176 |
| 73 | 275.9 | 0.7942 | 0.5391 |
| 76 | 285.8 | 0.7876 | 0.6233 |
| 78 | 292.1 | 0.7960 | 0.5615 |
| 80 | 299.1 | 0.7648 | 0.6240 |
| 82 | 307.0 | 0.7966 | 0.5403 |
| 84 | 316.6 | 0.7744 | 0.6642 |
| 86 | 323.6 | 0.7600 | 0.6170 |
| 89 | 333.2 | 0.7942 | 0.6194 |
| 91 | 340.5 | 0.8030 | 0.5410 |
| 93 | 349.4 | 0.7934 | 0.5612 |
| 96 | 358.2 | 0.7792 | 0.5948 |
| 98 | 365.6 | 0.7770 | 0.6843 |
| 100 | 372.8 | 0.8168 | 0.5017 |
| 102 | 381.1 | 0.8086 | 0.5018 |
| 105 | 390.2 | 0.8112 | 0.5001 |
| 106 | 395.0 | 0.8066 | 0.5295 |
| 108 | 401.6 | 0.8214 | 0.4959 |
| 109 | 408.6 | 0.7870 | 0.5914 |
| 112 | 418.1 | 0.7990 | 0.5373 |
| 114 | 426.1 | 0.7728 | 0.6975 |
| 116 | 433.4 | 0.7800 | 0.6437 |
| 118 | 441.3 | 0.7980 | 0.5212 |
| 121 | 449.3 | 0.7952 | 0.5588 |
| 123 | 459.1 | 0.7768 | 0.6331 |
| 126 | 469.1 | 0.8086 | 0.4915 |
| 127 | 474.0 | 0.7954 | 0.5455 |
| 130 | 483.5 | 0.8098 | 0.5175 |
| 131 | 487.7 | 0.8146 | 0.4895 |
| 133 | 496.6 | 0.8280 | 0.4586 |
| 135 | 503.3 | 0.7790 | 0.6457 |
| 138 | 513.1 | 0.8156 | 0.4858 |
| 140 | 520.6 | 0.8156 | 0.5172 |
| 142 | 528.2 | 0.8338 | 0.4528 |
| 144 | 536.1 | 0.7792 | 0.6129 |
| 147 | 545.4 | 0.8038 | 0.5590 |
| 149 | 552.3 | 0.8068 | 0.5048 |
| 151 | 560.2 | 0.8308 | 0.4549 |
| 153 | 569.6 | 0.7740 | 0.6707 |
| 156 | 578.1 | 0.8366 | 0.4427 |
| 158 | 586.2 | 0.8142 | 0.5177 |
| 160 | 593.5 | 0.8404 | 0.4328 |
| 161 | 598.0 | 0.8336 | 0.4408 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 176 | 0.57 | 0.00 | 1.93 | 0.57 | 3.08 | 0.04 |
| c1 | 91 | 1.17 | 0.00 | 4.13 | 1.18 | 6.48 | 0.04 |
| c2 | 37 | 2.89 | 0.00 | 9.97 | 2.89 | 15.76 | 0.04 |
| c3 | 19 | 5.77 | 0.00 | 18.80 | 5.77 | 30.48 | 0.04 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 77 | 72.85 |
| c1 | 2.0 | 2.13 | 165 | 140.84 |
| c2 | 4.0 | 5.16 | 399 | 293.94 |
| c3 | 8.0 | 9.72 | 752 | 579.97 |

Round time: None; aggregation: {'median': 0.0237, 'total': 3.828}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 327, 'accepted': 323, 'commits': 161, 'eval_skipped': 158, 'leaves': 4}
- traffic: sent 2175.9 MB, received 2149.3 MB
- peak memory (MB): clients {'c0': 316.8, 'c1': 323.6, 'c2': 320.8, 'c3': 317.5}, server 567.7
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.378 cores, max 0.927; top claude-desktop 0.192, cinnamon 0.073, Xorg 0.064, claude 0.012, mintreport-tray 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
