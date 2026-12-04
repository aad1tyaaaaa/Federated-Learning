# Run 20261204-045555_p4_dev_fedasync_mild_stable-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 379; wall clock: 603.9 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.221 | 94.66/94.69 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.222 | 46.51/46.83 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.241 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.238 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedasync; accuracy-time area 0.7369 over a 600.0 s budget; final accuracy 0.8210
- time to target 0.7: 136.3 s
- accepted updates per client: {'0': 169, '1': 131, '2': 53, '3': 26}
- traffic: down 2548.5 MB (method extras 0.0), up 2521.9 MB (extras 0.0)
- staleness of accepted updates (versions): mean 2.963, p50 2, p95 13, max 15; per client: c0 mean 1.237 / p95 3 / max 3 (n=169), c1 mean 1.893 / p95 3 / max 4 (n=131), c2 mean 6.113 / p95 7 / max 8 (n=53), c3 mean 13.154 / p95 15 / max 15 (n=26)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 87.69 ms = 0.995x (1.0x), c1 88.61 ms = 1.005x (1.0x), c2 215.97 ms = 2.45x (2.0x), c3 419.84 ms = 4.763x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 2 | 6.7 | 0.3510 | 2.0395 |
| 6 | 15.7 | 0.5010 | 1.4863 |
| 12 | 25.3 | 0.4846 | 1.2987 |
| 18 | 34.2 | 0.5662 | 1.1630 |
| 24 | 43.9 | 0.6166 | 1.0634 |
| 30 | 53.6 | 0.6320 | 0.9754 |
| 36 | 62.6 | 0.6520 | 0.9071 |
| 41 | 72.0 | 0.6618 | 0.9165 |
| 48 | 81.8 | 0.6632 | 0.8963 |
| 53 | 90.0 | 0.6796 | 0.8934 |
| 60 | 99.5 | 0.6956 | 0.7724 |
| 65 | 108.0 | 0.6922 | 0.7994 |
| 70 | 117.2 | 0.6878 | 0.8121 |
| 76 | 126.4 | 0.6986 | 0.8147 |
| 82 | 136.3 | 0.7040 | 0.7837 |
| 89 | 146.2 | 0.7344 | 0.7160 |
| 94 | 153.8 | 0.7336 | 0.7211 |
| 100 | 162.9 | 0.7348 | 0.6826 |
| 106 | 172.3 | 0.7552 | 0.6716 |
| 110 | 180.7 | 0.7394 | 0.6968 |
| 116 | 189.6 | 0.7158 | 0.7144 |
| 122 | 198.9 | 0.7514 | 0.6313 |
| 129 | 208.6 | 0.7572 | 0.6507 |
| 135 | 218.3 | 0.7710 | 0.6243 |
| 141 | 227.4 | 0.7636 | 0.6116 |
| 146 | 236.5 | 0.7638 | 0.6494 |
| 151 | 245.0 | 0.7310 | 0.7199 |
| 158 | 254.1 | 0.7494 | 0.6619 |
| 164 | 263.3 | 0.7804 | 0.5718 |
| 170 | 272.2 | 0.7986 | 0.5404 |
| 175 | 281.5 | 0.7686 | 0.6385 |
| 180 | 290.2 | 0.7744 | 0.6242 |
| 187 | 299.9 | 0.7786 | 0.6179 |
| 192 | 308.3 | 0.7704 | 0.5995 |
| 198 | 317.0 | 0.7674 | 0.5949 |
| 203 | 326.4 | 0.7772 | 0.5734 |
| 209 | 336.0 | 0.7830 | 0.5876 |
| 215 | 344.5 | 0.7890 | 0.5717 |
| 221 | 353.8 | 0.7902 | 0.5691 |
| 228 | 363.5 | 0.7980 | 0.5436 |
| 234 | 373.3 | 0.7840 | 0.5814 |
| 239 | 383.2 | 0.7754 | 0.6420 |
| 246 | 393.0 | 0.7924 | 0.5574 |
| 252 | 402.9 | 0.7808 | 0.5812 |
| 259 | 412.6 | 0.7770 | 0.5789 |
| 265 | 421.8 | 0.8174 | 0.4870 |
| 271 | 430.7 | 0.8056 | 0.5031 |
| 276 | 440.1 | 0.7894 | 0.5430 |
| 282 | 449.3 | 0.8104 | 0.5021 |
| 289 | 458.7 | 0.7962 | 0.5341 |
| 295 | 468.4 | 0.8050 | 0.5212 |
| 302 | 478.1 | 0.7948 | 0.5353 |
| 307 | 488.0 | 0.7934 | 0.5405 |
| 314 | 497.9 | 0.8036 | 0.5293 |
| 319 | 504.7 | 0.7978 | 0.5246 |
| 324 | 513.2 | 0.7948 | 0.5306 |
| 331 | 523.0 | 0.7970 | 0.5347 |
| 336 | 532.8 | 0.8192 | 0.4769 |
| 342 | 541.5 | 0.8148 | 0.5032 |
| 347 | 549.9 | 0.8036 | 0.5093 |
| 353 | 559.5 | 0.7984 | 0.5324 |
| 359 | 567.9 | 0.8284 | 0.4622 |
| 364 | 576.9 | 0.8126 | 0.4876 |
| 370 | 586.1 | 0.8042 | 0.5061 |
| 375 | 595.1 | 0.7992 | 0.5226 |
| 379 | 599.8 | 0.8210 | 0.4798 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 169 | 0.57 | 0.00 | 2.19 | 0.57 | 3.36 | 0.03 |
| c1 | 131 | 1.15 | 0.00 | 2.21 | 1.15 | 4.52 | 0.03 |
| c2 | 53 | 2.89 | 0.00 | 5.40 | 2.89 | 11.19 | 0.03 |
| c3 | 26 | 5.77 | 0.00 | 10.50 | 5.77 | 22.05 | 0.03 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 0.99 | 88 | 78.85 |
| c1 | 1.0 | 1.00 | 89 | 79.09 |
| c2 | 2.0 | 2.44 | 216 | 158.56 |
| c3 | 4.0 | 4.74 | 420 | 327.11 |

Round time: None; aggregation: {'median': 0.0262, 'total': 10.106}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 383, 'accepted': 379, 'commits': 379, 'eval_skipped': 379, 'leaves': 4}
- traffic: sent 2548.5 MB, received 2521.9 MB
- peak memory (MB): clients {'c0': 325.8, 'c1': 339.1, 'c2': 333.9, 'c3': 323.6}, server 546.5
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.384 cores, max 0.829; top claude-desktop 0.197, cinnamon 0.073, Xorg 0.067, mintreport-tray 0.011, claude 0.01

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
