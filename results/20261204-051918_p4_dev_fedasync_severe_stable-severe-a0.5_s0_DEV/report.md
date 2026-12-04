# Run 20261204-051918_p4_dev_fedasync_severe_stable-severe-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=severe, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 308; wall clock: 603.8 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 72.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.186 | 94.66/94.69 |
| c1 | 2.0 | 0.530 | 140.84 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.237 | 46.84/46.82 |
| c2 | 4.0 | 0.260 | 293.94 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.227 | 18.27/18.52 |
| c3 | 8.0 | 0.130 | 579.97 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.238 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedasync; accuracy-time area 0.6972 over a 600.0 s budget; final accuracy 0.7970
- time to target 0.7: 146.2 s
- accepted updates per client: {'0': 171, '1': 84, '2': 36, '3': 17}
- traffic: down 2076.1 MB (method extras 0.0), up 2049.5 MB (extras 0.0)
- staleness of accepted updates (versions): mean 2.958, p50 2, p95 15, max 23; per client: c0 mean 0.801 / p95 2 / max 3 (n=171), c1 mean 2.655 / p95 4 / max 5 (n=84), c2 mean 7.417 / p95 9 / max 9 (n=36), c3 mean 16.706 / p95 23 / max 23 (n=17)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 83.72 ms = 1.0x (1.0x), c1 186.39 ms = 2.226x (2.0x), c2 418.01 ms = 4.993x (4.0x), c3 877.36 ms = 10.479x (8.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 2 | 9.8 | 0.2676 | 2.2055 |
| 6 | 18.1 | 0.4014 | 1.6079 |
| 11 | 28.1 | 0.4174 | 1.7612 |
| 14 | 35.7 | 0.3624 | 1.9557 |
| 18 | 43.1 | 0.4476 | 1.5016 |
| 21 | 50.1 | 0.4574 | 1.4408 |
| 26 | 57.7 | 0.4924 | 1.2761 |
| 30 | 67.5 | 0.6212 | 1.0477 |
| 35 | 76.1 | 0.6196 | 1.0023 |
| 39 | 85.8 | 0.6442 | 0.9921 |
| 44 | 93.8 | 0.5374 | 1.2520 |
| 48 | 103.5 | 0.6742 | 0.8407 |
| 53 | 111.7 | 0.6532 | 0.9479 |
| 57 | 119.3 | 0.6812 | 0.8789 |
| 62 | 128.8 | 0.6266 | 1.1126 |
| 66 | 138.6 | 0.6222 | 1.0763 |
| 71 | 146.2 | 0.7050 | 0.7683 |
| 76 | 154.9 | 0.7404 | 0.7283 |
| 80 | 164.5 | 0.6772 | 0.9868 |
| 85 | 174.4 | 0.7300 | 0.7035 |
| 89 | 182.8 | 0.7228 | 0.8409 |
| 95 | 192.6 | 0.6802 | 0.9747 |
| 99 | 202.2 | 0.6904 | 0.9676 |
| 105 | 211.9 | 0.7216 | 0.7888 |
| 111 | 221.6 | 0.7158 | 0.8324 |
| 116 | 231.2 | 0.7256 | 0.8121 |
| 121 | 241.0 | 0.7410 | 0.7546 |
| 124 | 248.0 | 0.7122 | 0.8692 |
| 130 | 257.9 | 0.7482 | 0.7417 |
| 135 | 267.7 | 0.7624 | 0.7082 |
| 140 | 277.2 | 0.7462 | 0.7345 |
| 145 | 286.2 | 0.7754 | 0.5839 |
| 150 | 295.5 | 0.7618 | 0.7190 |
| 154 | 303.0 | 0.7470 | 0.7392 |
| 157 | 310.6 | 0.7566 | 0.7205 |
| 161 | 318.1 | 0.7588 | 0.6929 |
| 166 | 327.9 | 0.7608 | 0.6469 |
| 171 | 336.4 | 0.7750 | 0.6394 |
| 174 | 343.9 | 0.7748 | 0.6498 |
| 179 | 352.2 | 0.7796 | 0.6374 |
| 183 | 362.2 | 0.7430 | 0.8274 |
| 189 | 372.1 | 0.7618 | 0.6963 |
| 194 | 381.7 | 0.7460 | 0.7188 |
| 199 | 391.6 | 0.7888 | 0.5711 |
| 204 | 400.0 | 0.7804 | 0.5873 |
| 207 | 407.2 | 0.7888 | 0.5923 |
| 211 | 414.7 | 0.7916 | 0.5586 |
| 216 | 424.5 | 0.7598 | 0.7004 |
| 222 | 434.5 | 0.7830 | 0.6206 |
| 226 | 444.0 | 0.7774 | 0.6333 |
| 231 | 453.6 | 0.7514 | 0.7359 |
| 237 | 462.9 | 0.7950 | 0.5473 |
| 241 | 471.7 | 0.7806 | 0.6415 |
| 245 | 479.1 | 0.7818 | 0.5919 |
| 249 | 486.8 | 0.7780 | 0.6276 |
| 254 | 496.2 | 0.7604 | 0.7049 |
| 259 | 505.9 | 0.7768 | 0.6087 |
| 263 | 513.4 | 0.7770 | 0.6090 |
| 268 | 523.1 | 0.7746 | 0.6659 |
| 273 | 532.7 | 0.7470 | 0.7740 |
| 279 | 542.2 | 0.7854 | 0.5732 |
| 282 | 549.6 | 0.7740 | 0.6031 |
| 287 | 557.0 | 0.7920 | 0.5556 |
| 290 | 564.4 | 0.7838 | 0.6149 |
| 294 | 573.8 | 0.8006 | 0.5292 |
| 299 | 583.4 | 0.8020 | 0.5517 |
| 305 | 590.9 | 0.7956 | 0.5606 |
| 308 | 597.3 | 0.7970 | 0.5875 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 171 | 0.57 | 0.00 | 2.09 | 0.57 | 3.25 | 0.03 |
| c1 | 84 | 1.17 | 0.00 | 4.66 | 1.17 | 7.04 | 0.03 |
| c2 | 36 | 2.89 | 0.00 | 10.45 | 2.89 | 16.27 | 0.03 |
| c3 | 17 | 5.77 | 0.00 | 21.93 | 5.86 | 33.47 | 0.03 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 84 | 72.85 |
| c1 | 2.0 | 2.23 | 186 | 140.84 |
| c2 | 4.0 | 4.99 | 418 | 293.94 |
| c3 | 8.0 | 10.48 | 877 | 579.97 |

Round time: None; aggregation: {'median': 0.0255, 'total': 8.143}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 312, 'accepted': 308, 'commits': 308, 'eval_skipped': 308, 'leaves': 4}
- traffic: sent 2076.1 MB, received 2049.5 MB
- peak memory (MB): clients {'c0': 328.5, 'c1': 325.4, 'c2': 328.6, 'c3': 322.3}, server 549.8
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.382 cores, max 0.761; top claude-desktop 0.195, cinnamon 0.075, Xorg 0.065, claude 0.012, mintreport-tray 0.011

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
