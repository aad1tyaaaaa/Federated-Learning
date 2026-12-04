# Batch p5_check2

Ledger: `ledger.csv` (5 attempts, 5 done, 0 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## check

| cell | seed | area | final val acc | time to target (s) | MB to target | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add | 0 | 0.2468 | 0.2680 | censored | censored | 1 | 1 | c0:1 | 0.0/0/0 | 113.1 (0.0) | 93.2 (0.0) | 211.006 |  | `20261204-131313_p5_check2_add_harsh-mild-a0.5_s0_CHECK` |
| fedavg | 0 | 0.3253 | 0.5000 | censored | censored | 3 | 10 | c0:4 c1:3 c2:3 | 0.0/0/0 | 99.8 (0.0) | 79.9 (0.0) | 211.006 |  | `20261204-125241_p5_check2_fedavg_harsh-mild-a0.5_s0_CHECK` |
| fedavg_wait | 0 | 0.3515 | 0.5190 | censored | censored | 3 | 11 | c0:4 c1:3 c2:3 c3:1 | 0.0/0/0 | 93.2 (0.0) | 73.2 (0.0) | 211.005 |  | `20261204-125749_p5_check2_fedavg_wait_harsh-mild-a0.5_s0_CHECK` |
| fedbuff | 0 | 0.4997 | 0.6186 | censored | censored | 13 | 27 | c0:13 c1:9 c2:3 c3:2 | 1.111/3/5 | 206.3 (0.0) | 179.7 (0.0) | 211.006 | ok | `20261204-130805_p5_check2_fedbuff_harsh-mild-a0.5_s0_CHECK` |
| safa | 0 | 0.4224 | 0.4806 | censored | censored | 9 | 18 | c0:7 c1:7 c2:3 c3:1 | 0.611/2/2 | 153.1 (0.0) | 126.4 (0.0) | 211.004 | ok | `20261204-130256_p5_check2_safa_harsh-mild-a0.5_s0_CHECK` |

Outages (emu/outages.py): recovery = rejoin -> the client's next accepted update.

| run | client | left at (s) | reason | down (s) | recovery (s) | re-send |
|---|---|---|---|---|---|---|
| add s0 | c2 | 60.0 | hb_timeout | 22.49 | none | none |
| add s0 | c3 | 115.3 | hb_timeout | 11.02 | none | none |
| add s0 | c1 | 171.3 | hb_timeout | 9.74 | none | none |
| fedavg s0 | c2 | 60.9 | hb_timeout | 19.61 | 76.9 | none |
| fedavg s0 | c3 | 114.6 | hb_timeout | 11.6 | none | none |
| fedavg s0 | c1 | 170.9 | hb_timeout | 10.08 | none | none |
| fedavg_wait s0 | c2 | 60.5 | hb_timeout | 22.31 | 74.54 | none |
| fedavg_wait s0 | c3 | 113.8 | hb_timeout | 12.61 | none | none |
| fedavg_wait s0 | c1 | 171.3 | hb_timeout | 9.79 | none | none |
| fedbuff s0 | c2 | 60.5 | hb_timeout | 21.37 | 57.6 | none |
| fedbuff s0 | c3 | 114.1 | hb_timeout | 12.22 | 65.19 | none |
| fedbuff s0 | c1 | 171.6 | hb_timeout | 9.39 | 5.92 | accepted |
| safa s0 | c2 | 61.0 | hb_timeout | 22.2 | 59.15 | none |
| safa s0 | c3 | 114.3 | hb_timeout | 12.57 | none | rejected:stale |
| safa s0 | c1 | 169.4 | hb_timeout | 12.0 | 22.35 | none |

| run | tasks lost to outages per client (lost/tasks) |
|---|---|
| add s0 | c0: 0/7 c1: 0/6 c2: 0/3 c3: 1/2 |
| fedavg s0 | c0: 0/4 c1: 1/4 c2: 1/4 c3: 1/3 |
| fedavg_wait s0 | c0: 0/4 c1: 1/4 c2: 0/3 c3: 1/3 |
| fedbuff s0 | c0: 0/14 c1: 0/10 c2: 1/5 c3: 1/4 |
| safa s0 | c0: 0/8 c1: 1/8 c2: 1/5 c3: 1/3 |

![check](plot_check.png)

Accuracy vs cumulative traffic (MB down + up, all clients):

![check MB](plot_check_mb.png)

