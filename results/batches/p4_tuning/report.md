# Batch p4_tuning

Ledger: `ledger.csv` (5 attempts, 5 done, 0 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## stable-severe-a0.5

| cell | seed | area | final val acc | time to target (s) | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fedasync_a0.6 | 0 | 0.7026 | 0.7954 | 157.1388 | 306 | 306 | c0:169 c1:83 c2:36 c3:18 | 2.977/15/21 | 2062.8 (0.0) | 2042.8 (0.0) | 603.666 | host-disturbed: 35/302 tasks > 1.25x per-client p25 turnaround (c0:35) | `20261204-033824_p4_tuning_fedasync_a0.6_stable-severe-a0.5_s0_TUNING` |
| fedasync_a0.9 | 0 | 0.7040 | 0.8110 | 108.7392 | 309 | 309 | c0:169 c1:87 c2:37 c3:16 | 2.932/16/25 | 2082.7 (0.0) | 2062.8 (0.0) | 603.555 | host-disturbed: 42/305 tasks > 1.25x per-client p25 turnaround (c0:42) | `20261204-040155_p4_tuning_fedasync_a0.9_stable-severe-a0.5_s0_TUNING` |
| fedavg_ref | 0 | 0.5625 | 0.7312 | 412.3151 | 13 | 54 | c0:14 c1:14 c2:13 c3:13 | 0.0/0/0 | 372.7 (0.0) | 366.0 (0.0) | 601.004 | ok | `20261204-032641_p4_tuning_fedavg_ref_stable-severe-a0.5_s0_TUNING` |
| fedbuff_eta0.5 | 0 | 0.7048 | 0.7836 | 150.1186 | 162 | 325 | c0:178 c1:91 c2:38 c3:18 | 1.48/8/12 | 2189.2 (0.0) | 2162.6 (0.0) | 603.797 | host-disturbed: 41/321 tasks > 1.25x per-client p25 turnaround (c0:41) | `20261204-031456_p4_tuning_fedbuff_eta0.5_stable-severe-a0.5_s0_TUNING` |
| fedbuff_eta1.0 | 0 | 0.7407 | 0.8234 | 75.794 | 162 | 324 | c0:179 c1:90 c2:37 c3:18 | 1.469/7/11 | 2182.5 (0.0) | 2156.0 (0.0) | 601.783 | host-disturbed: 35/320 tasks > 1.25x per-client p25 turnaround (c0:35) | `20261204-035012_p4_tuning_fedbuff_eta1.0_stable-severe-a0.5_s0_TUNING` |

![stable-severe-a0.5](plot_stable-severe-a0.5.png)

