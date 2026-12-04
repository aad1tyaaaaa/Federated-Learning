# Batch p5_dev

Ledger: `ledger.csv` (12 attempts, 10 done, 2 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## harsh

| cell | seed | area | final val acc | time to target (s) | MB to target | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add_harsh | 0 | 0.5078 | 0.6506 | censored | censored | 36 | 37 | c0:33 c1:3 c2:1 | 0.0/0/0 | 352.7 (0.0) | 352.7 (0.0) | 601.014 | host-disturbed: 14/32 tasks > 1.25x per-client p25 compute/step (c0:14) | `20261204-161713_p5_dev_add_harsh_harsh-mild-a0.5_s0_DEV` |
| fedavg_harsh | 0 | 0.5056 | 0.7040 | 591.4012 | 505.79 | 10 | 28 | c0:10 c1:9 c2:7 c3:2 | 0.0/0/0 | 266.2 (0.0) | 246.2 (0.0) | 601.007 | ok | `20261204-155352_p5_dev_fedavg_harsh_harsh-mild-a0.5_s0_DEV` |
| fedavg_wait_harsh | 0 | 0.4794 | 0.6830 | censored | censored | 8 | 28 | c0:8 c1:7 c2:6 c3:7 | 0.0/0/0 | 226.3 (0.0) | 193.0 (0.0) | 601.013 | ok | `20261204-165213_p5_dev_fedavg_wait_harsh_harsh-mild-a0.5_s0_DEV` |
| fedbuff_harsh | 0 | 0.6338 | 0.7326 | 279.1642 | 545.67 | 49 | 99 | c0:52 c1:25 c2:15 c3:7 | 1.394/5/9 | 678.7 (0.0) | 658.8 (0.0) | 601.005 | host-disturbed: 28/95 tasks > 1.25x per-client p25 compute/step (c0:17 c1:6 c2:4 c3:1) | `20261204-160531_p5_dev_fedbuff_harsh_harsh-mild-a0.5_s0_DEV` |
| safa_harsh | 0 | 0.5847 | 0.6934 | censored | censored | 25 | 51 | c0:25 c1:18 c2:8 | 0.314/1/1 | 465.8 (0.0) | 425.9 (0.0) | 601.013 | host-disturbed: 6/48 tasks > 1.25x per-client p25 compute/step (c0:1 c2:5) | `20261204-170352_p5_dev_safa_harsh_harsh-mild-a0.5_s0_DEV` |

Outages (emu/outages.py): recovery = rejoin -> the client's next accepted update.

| run | client | left at (s) | reason | down (s) | recovery (s) | re-send |
|---|---|---|---|---|---|---|
| add_harsh s0 | c1 | 171.1 | hb_timeout | 9.97 | 94.14 | none |
| add_harsh s0 | c2 | 289.9 | hb_timeout | 22.18 | none | none |
| add_harsh s0 | c3 | 439.8 | hb_timeout | 11.39 | none | none |
| fedavg_harsh s0 | c1 | 171.6 | hb_timeout | 9.48 | 18.87 | rejected:stale |
| fedavg_harsh s0 | c2 | 290.2 | hb_timeout | 23.47 | 80.92 | rejected:stale |
| fedavg_harsh s0 | c3 | 439.9 | hb_timeout | 11.45 | 79.46 | none |
| fedavg_wait_harsh s0 | c1 | 169.8 | hb_timeout | 11.24 | 67.71 | none |
| fedavg_wait_harsh s0 | c2 | 290.6 | hb_timeout | 21.24 | 149.98 | rejected:stale |
| fedavg_wait_harsh s0 | c3 | 440.2 | hb_timeout | 11.13 | 59.61 | none |
| fedbuff_harsh s0 | c1 | 171.4 | hb_timeout | 9.61 | 1.16 | accepted |
| fedbuff_harsh s0 | c2 | 289.7 | hb_timeout | 20.61 | 11.11 | accepted |
| fedbuff_harsh s0 | c3 | 439.5 | hb_timeout | 11.74 | 36.87 | none |
| safa_harsh s0 | c1 | 169.4 | hb_timeout | 11.58 | 8.55 | none |
| safa_harsh s0 | c2 | 290.1 | hb_timeout | 20.49 | 31.41 | none |
| safa_harsh s0 | c3 | 439.2 | hb_timeout | 12.52 | none | none |

| run | tasks lost to outages per client (lost/tasks) |
|---|---|
| add_harsh s0 | c0: 0/42 c1: 0/10 c2: 0/2 c3: 0/1 |
| fedavg_harsh s0 | c0: 0/11 c1: 1/11 c2: 1/10 c3: 1/11 |
| fedavg_wait_harsh s0 | c0: 0/9 c1: 1/9 c2: 1/8 c3: 1/9 |
| fedbuff_harsh s0 | c0: 0/53 c1: 0/26 c2: 0/16 c3: 1/9 |
| safa_harsh s0 | c0: 0/25 c1: 1/20 c2: 1/14 c3: 1/14 |

![harsh](plot_harsh.png)

Accuracy vs cumulative traffic (MB down + up, all clients):

![harsh MB](plot_harsh_mb.png)

## moderate

| cell | seed | area | final val acc | time to target (s) | MB to target | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add_moderate | 0 | 0.5858 | 0.6822 | censored | censored | 101 | 101 | c0:101 | 0.0/0/0 | 678.8 (0.0) | 672.1 (0.0) | 606.312 | host-disturbed: 30/100 tasks > 1.25x per-client p25 compute/step (c0:30) | `20261204-162853_p5_dev_add_moderate_moderate-mild-a0.5_s0_DEV` |
| fedavg_moderate | 0 | 0.5058 | 0.6842 | censored | censored | 8 | 35 | c0:9 c1:9 c2:9 c3:8 | 0.0/0/0 | 239.6 (0.0) | 239.6 (0.0) | 601.005 | ok | `20261204-173101_p5_dev_fedavg_moderate_moderate-mild-a0.5_s0_DEV` |
| fedavg_wait_moderate | 0 | 0.5130 | 0.7152 | 584.4069 | 479.18 | 9 | 38 | c0:10 c1:10 c2:9 c3:9 | 0.0/0/0 | 259.6 (0.0) | 252.9 (0.0) | 601.004 | ok | `20261204-154217_p5_dev_fedavg_wait_moderate_moderate-mild-a0.5_s0_DEV` |
| fedbuff_moderate | 0 | 0.7002 | 0.8124 | 167.668 | 652.12 | 86 | 173 | c0:92 c1:51 c2:20 c3:10 | 1.462/7/9 | 1171.1 (0.0) | 1151.2 (0.0) | 601.236 | host-disturbed: 28/169 tasks > 1.25x per-client p25 compute/step (c0:21 c2:7) | `20261204-171727_p5_dev_fedbuff_moderate_moderate-mild-a0.5_s0_DEV` |
| safa_moderate | 0 | 0.5723 | 0.7178 | 575.252 | 718.72 | 19 | 57 | c0:20 c1:19 c2:9 c3:9 | 0.316/1/1 | 399.3 (0.0) | 379.3 (0.0) | 601.005 | host-disturbed: 13/53 tasks > 1.25x per-client p25 compute/step (c0:5 c1:4 c2:2 c3:2) | `20261204-164035_p5_dev_safa_moderate_moderate-mild-a0.5_s0_DEV` |

![moderate](plot_moderate.png)

Accuracy vs cumulative traffic (MB down + up, all clients):

![moderate MB](plot_moderate_mb.png)

