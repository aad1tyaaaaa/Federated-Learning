# Run 20261204-054239_p4_dev_fedbuff_mild_stable-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=stable, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: time_budget; versions: 199; wall clock: 603.9 s
- git: 4e0edcb4f6 dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout None s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms 100Mbit] down[5ms 100Mbit] | 10.224 | 94.41/94.71 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms 50Mbit] down[10ms 50Mbit] | 20.217 | 46.51/46.82 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms 20Mbit] down[20ms 20Mbit] | 40.247 | 18.27/18.52 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms 10Mbit] down[40ms 10Mbit] | 80.238 | 8.79/8.74 |

## Metrics (fl/metrics.py)

- strategy: fedbuff; accuracy-time area 0.7613 over a 600.0 s budget; final accuracy 0.8190
- time to target 0.7: 76.3 s
- accepted updates per client: {'0': 178, '1': 139, '2': 55, '3': 27}
- traffic: down 2681.6 MB (method extras 0.0), up 2655.0 MB (extras 0.0)
- staleness of accepted updates (versions): mean 1.489, p50 1, p95 6, max 8; per client: c0 mean 0.551 / p95 1 / max 2 (n=178), c1 mean 1.014 / p95 2 / max 2 (n=139), c2 mean 3.182 / p95 4 / max 4 (n=55), c3 mean 6.667 / p95 8 / max 8 (n=27)
- placement: clients [0, 1, 2, 3] share a physical core with the server / tc sidecars (SMT sibling)
- achieved slowdown (in-run ms/step; target): c0 79.42 ms = 1.011x (1.0x), c1 77.65 ms = 0.989x (1.0x), c2 194.7 ms = 2.479x (2.0x), c3 401.57 ms = 5.113x (4.0x)

## Accuracy vs wall clock

| version | t (s) | accuracy | loss |
|---|---|---|---|
| 0 | 0.0 | 0.1654 | 2.2985 |
| 1 | 6.7 | 0.4134 | 1.9418 |
| 3 | 15.1 | 0.4762 | 1.4769 |
| 6 | 24.4 | 0.5920 | 1.1422 |
| 9 | 33.6 | 0.5890 | 1.1234 |
| 12 | 41.6 | 0.6540 | 0.9688 |
| 15 | 51.0 | 0.6830 | 0.8405 |
| 18 | 58.9 | 0.6880 | 0.8014 |
| 20 | 66.9 | 0.6436 | 0.9832 |
| 23 | 76.3 | 0.7026 | 0.8822 |
| 26 | 83.7 | 0.6884 | 0.8533 |
| 29 | 93.2 | 0.7200 | 0.7893 |
| 32 | 101.8 | 0.7366 | 0.7140 |
| 35 | 111.8 | 0.7214 | 0.7464 |
| 38 | 119.5 | 0.7456 | 0.7176 |
| 41 | 127.6 | 0.6956 | 0.8160 |
| 44 | 137.1 | 0.7678 | 0.6117 |
| 47 | 144.5 | 0.7726 | 0.5964 |
| 49 | 152.8 | 0.7216 | 0.7324 |
| 52 | 161.5 | 0.7764 | 0.6089 |
| 55 | 170.1 | 0.7674 | 0.5958 |
| 58 | 179.3 | 0.7604 | 0.6082 |
| 61 | 187.6 | 0.7674 | 0.6196 |
| 63 | 194.9 | 0.7588 | 0.6506 |
| 66 | 204.3 | 0.7534 | 0.7331 |
| 70 | 213.7 | 0.7922 | 0.5574 |
| 73 | 222.9 | 0.7842 | 0.5763 |
| 76 | 231.7 | 0.7912 | 0.5541 |
| 79 | 241.6 | 0.7780 | 0.5971 |
| 82 | 250.8 | 0.8060 | 0.5339 |
| 86 | 260.7 | 0.7932 | 0.5602 |
| 89 | 269.5 | 0.8064 | 0.5204 |
| 92 | 277.7 | 0.7908 | 0.5500 |
| 95 | 286.8 | 0.7988 | 0.5377 |
| 98 | 295.6 | 0.7906 | 0.5775 |
| 101 | 303.8 | 0.8012 | 0.5288 |
| 104 | 313.2 | 0.8140 | 0.5020 |
| 107 | 320.7 | 0.8288 | 0.4524 |
| 109 | 328.8 | 0.7942 | 0.5929 |
| 112 | 338.0 | 0.7934 | 0.5527 |
| 115 | 345.4 | 0.7854 | 0.6180 |
| 118 | 354.8 | 0.7930 | 0.5472 |
| 121 | 362.9 | 0.8060 | 0.5390 |
| 124 | 372.8 | 0.7772 | 0.5938 |
| 127 | 382.8 | 0.8242 | 0.4739 |
| 130 | 391.1 | 0.8332 | 0.4555 |
| 132 | 397.2 | 0.7970 | 0.5505 |
| 135 | 405.6 | 0.7692 | 0.6448 |
| 138 | 415.1 | 0.7952 | 0.5417 |
| 141 | 424.1 | 0.8448 | 0.4492 |
| 144 | 433.8 | 0.8266 | 0.4690 |
| 146 | 440.1 | 0.8206 | 0.4707 |
| 149 | 448.1 | 0.7928 | 0.5549 |
| 152 | 457.1 | 0.8092 | 0.5039 |
| 155 | 466.2 | 0.8244 | 0.4807 |
| 158 | 475.2 | 0.8214 | 0.4861 |
| 160 | 482.4 | 0.8256 | 0.4873 |
| 164 | 492.4 | 0.8192 | 0.4759 |
| 166 | 499.6 | 0.7964 | 0.5732 |
| 169 | 508.5 | 0.8400 | 0.4344 |
| 172 | 517.2 | 0.8376 | 0.4459 |
| 174 | 524.6 | 0.8344 | 0.4601 |
| 177 | 531.8 | 0.8272 | 0.4438 |
| 180 | 541.1 | 0.8050 | 0.5448 |
| 183 | 550.9 | 0.8288 | 0.4616 |
| 186 | 559.3 | 0.8302 | 0.4528 |
| 189 | 568.2 | 0.8444 | 0.4134 |
| 192 | 576.5 | 0.8398 | 0.4317 |
| 195 | 585.0 | 0.8374 | 0.4419 |
| 198 | 594.1 | 0.8304 | 0.4533 |
| 199 | 597.6 | 0.8190 | 0.4866 |

## Per-task timing (medians, s)

Clock: unix time on the shared host clock (see fl/server.py). download = server dispatch -> client has the model; queue = waiting behind an earlier task; compute = local training; upload = client starts sending -> server has the update; idle = update accepted -> next task.

| client | tasks | download | queue | compute | upload | turnaround | idle wait |
|---|---|---|---|---|---|---|---|
| c0 | 178 | 0.57 | 0.00 | 1.99 | 0.57 | 3.14 | 0.04 |
| c1 | 139 | 1.14 | 0.00 | 1.94 | 1.14 | 4.24 | 0.03 |
| c2 | 55 | 2.89 | 0.00 | 4.87 | 2.89 | 10.66 | 0.04 |
| c3 | 27 | 5.77 | 0.00 | 10.04 | 5.82 | 21.66 | 0.04 |

In-run compute vs calibration (median per task; step = compute / K):

| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |
|---|---|---|---|---|
| c0 | 1.0 | 1.00 | 79 | 78.85 |
| c1 | 1.0 | 0.98 | 78 | 79.09 |
| c2 | 2.0 | 2.45 | 195 | 158.56 |
| c3 | 4.0 | 5.06 | 402 | 327.11 |

Round time: None; aggregation: {'median': 0.0226, 'total': 4.603}

## Counters and memory

- counters: {'joins': 4, 'dispatched': 403, 'accepted': 399, 'commits': 199, 'eval_skipped': 199, 'leaves': 4}
- traffic: sent 2681.6 MB, received 2655.0 MB
- peak memory (MB): clients {'c0': 320.9, 'c1': 327.4, 'c2': 316.3, 'c3': 321.1}, server 576.9
- host interference (CPU of non-experiment processes, emu/hostload.py): mean 0.37 cores, max 0.889; top claude-desktop 0.188, cinnamon 0.072, Xorg 0.064, claude 0.011, mintreport-tray 0.01

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
