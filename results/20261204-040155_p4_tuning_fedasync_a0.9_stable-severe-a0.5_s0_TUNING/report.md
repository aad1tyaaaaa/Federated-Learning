# Run 20261204-040155_p4_tuning_fedasync_a0.9_stable-severe-a0.5_s0_TUNING

- label: **TUNING**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 309; wall clock: 603.6 s
- git: baa6ab7002 dirty=True; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.195 | 94.38/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.23 | 46.52/46.83 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.233 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.252 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedasync; accuracy-time area 0.7040 over a 600.0 s budget; final accuracy 0.8110
- time to target 0.7: 108.7 s
- accepted updates per client: {'0': 169, '1': 87, '2': 37, '3': 16}
- traffic: down 2082.7 MB (method extras 0.0), up 2062.8 MB (extras 0.0)
- staleness of accepted updates (versions): mean 2.932, p50 2, p95 16, max 25; per client: c0 mean 0.817 / p95 2 / max 3 (n=169), c1 mean 2.552 / p95 4 / max 4 (n=87), c2 mean 7.324 / p95 9 / max 10 (n=37), c3 mean 17.188 / p95 25 / max 25 (n=16)
- rejected updates by reason: {'stopped': 1}
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 84.65 ms = 1.0x (1.0x), c1 178.72 ms = 2.111x (2.0x), c2 404.77 ms = 4.782x (4.0x), c3 908.24 ms = 10.73x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 2 | 9.5 | 0.2598 | 2.6475 |
| 7 | 19.1 | 0.4490 | 1.8561 |
| 12 | 28.8 | 0.4404 | 1.6707 |
| 17 | 38.7 | 0.6194 | 1.0670 |
| 22 | 48.6 | 0.5358 | 1.3134 |
| 26 | 58.0 | 0.5330 | 1.3397 |
| 32 | 67.1 | 0.5396 | 1.1662 |
| 36 | 75.7 | 0.5572 | 1.1215 |
| 40 | 83.8 | 0.4922 | 1.5360 |
| 46 | 93.7 | 0.6190 | 1.0648 |
| 50 | 101.2 | 0.6836 | 0.8861 |
| 54 | 108.7 | 0.7200 | 0.8279 |
| 57 | 116.4 | 0.6810 | 0.9033 |
| 62 | 125.7 | 0.7010 | 0.8414 |
| 67 | 135.2 | 0.7068 | 0.7870 |
| 71 | 142.2 | 0.7290 | 0.7391 |
| 74 | 149.8 | 0.7248 | 0.8262 |
| 80 | 159.7 | 0.7054 | 0.9211 |
| 85 | 169.5 | 0.7366 | 0.8381 |
| 89 | 176.9 | 0.7234 | 0.8672 |
| 93 | 185.9 | 0.7342 | 0.7216 |
| 98 | 195.2 | 0.7028 | 0.9426 |
| 103 | 202.7 | 0.7532 | 0.6940 |
| 107 | 212.6 | 0.6228 | 1.1771 |
| 113 | 222.5 | 0.7792 | 0.6207 |
| 117 | 230.0 | 0.7164 | 0.8566 |
| 121 | 237.5 | 0.7568 | 0.6660 |
| 124 | 244.9 | 0.7594 | 0.7333 |
| 128 | 252.4 | 0.7564 | 0.6617 |
| 132 | 260.0 | 0.7810 | 0.6275 |
| 136 | 267.6 | 0.7238 | 0.7886 |
| 140 | 277.6 | 0.7732 | 0.5877 |
| 145 | 285.9 | 0.7646 | 0.6963 |
| 150 | 294.9 | 0.7572 | 0.6389 |
| 154 | 304.0 | 0.6910 | 1.0431 |
| 159 | 312.7 | 0.7558 | 0.6446 |
| 163 | 322.3 | 0.7394 | 0.8199 |
| 168 | 329.9 | 0.7332 | 0.7947 |
| 172 | 339.9 | 0.7664 | 0.6136 |
| 177 | 348.1 | 0.7784 | 0.6598 |
| 181 | 357.2 | 0.7848 | 0.5837 |
| 186 | 366.3 | 0.7192 | 0.9347 |
| 191 | 374.0 | 0.7694 | 0.6141 |
| 194 | 381.4 | 0.7760 | 0.6760 |
| 198 | 388.8 | 0.7678 | 0.6533 |
| 202 | 396.3 | 0.7724 | 0.6538 |
| 206 | 404.3 | 0.7816 | 0.5820 |
| 209 | 411.1 | 0.7806 | 0.6108 |
| 213 | 419.3 | 0.7796 | 0.5892 |
| 218 | 429.2 | 0.7994 | 0.5553 |
| 223 | 436.7 | 0.7808 | 0.6111 |
| 226 | 444.4 | 0.7848 | 0.6487 |
| 230 | 452.0 | 0.7706 | 0.6356 |
| 234 | 461.7 | 0.7514 | 0.7696 |
| 241 | 471.1 | 0.7662 | 0.6825 |
| 244 | 478.1 | 0.7860 | 0.6173 |
| 249 | 487.8 | 0.7508 | 0.7659 |
| 253 | 497.3 | 0.7340 | 0.8106 |
| 259 | 504.9 | 0.7880 | 0.6144 |
| 263 | 514.6 | 0.7306 | 0.8327 |
| 269 | 524.5 | 0.7852 | 0.5718 |
| 273 | 533.8 | 0.7962 | 0.5741 |
| 279 | 543.5 | 0.7392 | 0.8094 |
| 285 | 553.4 | 0.8016 | 0.5541 |
| 288 | 560.8 | 0.7796 | 0.6403 |
| 293 | 568.2 | 0.7938 | 0.5666 |
| 296 | 575.6 | 0.7988 | 0.5822 |
| 301 | 585.1 | 0.7872 | 0.6107 |
| 306 | 594.6 | 0.7856 | 0.6311 |
| 309 | 599.8 | 0.8110 | 0.4814 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 169 | 0.57 | 0.00 | 2.12 | 0.57 | 3.28 | 0.03 |
| c1 | 87 | 1.17 | 0.00 | 4.47 | 1.18 | 6.86 | 0.03 |
| c2 | 37 | 2.89 | 0.00 | 10.12 | 2.89 | 15.97 | 0.03 |
| c3 | 16 | 5.77 | 0.01 | 22.71 | 5.86 | 34.33 | 0.03 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 85 | 72.85 |
| c1 | 2.0 | 2.11 | 179 | 140.84 |
| c2 | 4.0 | 4.78 | 405 | 293.94 |
| c3 | 8.0 | 10.73 | 908 | 579.97 |

Round time: None; aggregation: {'median': 0.0252, 'total': 7.846}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 313, 'accepted': 309, 'commits': 309, 'eval_skipped': 309, 'leaves': 4, 'rejected_stopped': 1}
- traffic: sent 2082.7 MB, received 2062.8 MB
- peak memory (MB): clients {'c0': 326.3, 'c1': 330.4, 'c2': 330.8, 'c3': 326.8}, server 553.2
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.385 cores, max 1.011; top claude-desktop 0.202, cinnamon 0.072, Xorg 0.064, claude 0.012, mintreport-tray 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
