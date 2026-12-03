# Batch p4_check

Ledger: `ledger.csv` (2 attempts, 2 done, 0 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## check

| cell | seed | area | final val acc | time to target (s) | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fedasync | 0 | 0.4580 | 0.6448 | censored | 41 | 41 | c0:24 c1:12 c2:4 c3:1 | 2.488/9/25 | 299.4 (0.0) | 272.8 (0.0) | 93.608 | ok | `20261204-030644_p4_check_fedasync_stable-severe-a0.5_s0_CHECK` |
| fedbuff | 0 | 0.5059 | 0.6874 | 85.1632 | 23 | 46 | c0:26 c1:13 c2:5 c3:2 | 1.391/4/12 | 332.7 (0.0) | 306.1 (0.0) | 93.593 | ok | `20261204-031000_p4_check_fedbuff_stable-severe-a0.5_s0_CHECK` |

![check](plot_check.png)

