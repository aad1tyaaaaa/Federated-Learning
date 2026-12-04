# Batch p5_check

Ledger: `ledger.csv` (5 attempts, 5 done, 0 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## check

| cell | seed | area | final val acc | time to target (s) | MB to target | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add | 0 | 0.2852 | 0.3402 | censored | censored | 2 | 2 | c1:2 | 0.0/0/0 | 346.0 (0.0) | 206.3 (0.0) | 211.006 |  | `20261204-123306_p5_check_add_harsh-mild-a0.5_s0_CHECK` |
| fedavg | 0 | 0.3131 | 0.3842 | censored | censored | 3 | 7 | c0:4 c1:2 c2:1 | 0.0/0/0 | 93.2 (0.0) | 73.2 (0.0) | 211.009 |  | `20261204-121231_p5_check_fedavg_harsh-mild-a0.5_s0_CHECK` |
| fedavg_wait | 0 | 0.3228 | 0.3952 | censored | censored | 3 | 9 | c0:4 c1:2 c2:2 c3:1 | 0.0/0/0 | 86.5 (0.0) | 66.6 (0.0) | 211.005 |  | `20261204-121742_p5_check_fedavg_wait_harsh-mild-a0.5_s0_CHECK` |
| fedbuff | 0 | 0.5639 | 0.6546 | 168.2062 | 405.92 | 16 | 33 | c0:13 c1:14 c2:4 c3:2 | 1.061/4/6 | 246.2 (0.0) | 226.3 (0.0) | 211.006 | host-disturbed: 3/25 tasks > 1.25x per-client p25 compute/step (c0:3) | `20261204-122758_p5_check_fedbuff_harsh-mild-a0.5_s0_CHECK` |
| safa | 0 | 0.3914 | 0.5438 | censored | censored | 10 | 19 | c0:7 c1:7 c2:3 c3:2 | 0.895/4/4 | 153.1 (0.0) | 126.4 (0.0) | 211.006 | host-disturbed: 2/12 tasks > 1.25x per-client p25 compute/step (c0:2) | `20261204-122249_p5_check_safa_harsh-mild-a0.5_s0_CHECK` |

![check](plot_check.png)

Accuracy vs cumulative traffic (MB down + up, all clients):

![check MB](plot_check_mb.png)

