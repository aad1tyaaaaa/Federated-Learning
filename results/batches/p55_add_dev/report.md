# Batch p55_add_dev

Ledger: `ledger.csv` (4 attempts, 3 done, 1 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## harsh

| cell | seed | area | final val acc | time to target (s) | MB to target | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | probe MB | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add_th1.5_eps0.5 | 0 | 0.5056 | 0.5858 | censored | censored | 40 | 40 | c0:37 c1:3 | 0.0/0/0 | 422.0 (0.0) | 415.4 (0.0) | 58.76 | 601.005 | host-disturbed: 5/36 tasks > 1.25x per-client p25 compute/step (c0:5) | `20261204-191846_p55_add_dev_add_th1.5_eps0.5_harsh-mild-a0.5_s0_DEV` |
| add_th6.0_eps0.5 | 0 | 0.5422 | 0.7046 | 355.8122 | 470.2 | 30 | 41 | c0:27 c1:12 c2:2 | 0.0/0/0 | 413.4 (0.0) | 399.9 (0.0) | 28.07 | 601.008 | host-disturbed: 11/37 tasks > 1.25x per-client p25 compute/step (c0:11) | `20261204-193024_p55_add_dev_add_th6.0_eps0.5_harsh-mild-a0.5_s0_DEV` |
| fedavg_ref | 0 | 0.5062 | 0.7040 | 589.7551 | 505.79 | 10 | 28 | c0:10 c1:9 c2:7 c3:2 | 0.0/0/0 | 266.2 (0.0) | 246.2 (0.0) | 0 | 601.007 | host-disturbed: 4/23 tasks > 1.25x per-client p25 compute/step (c0:1 c2:3) | `20261204-190709_p55_add_dev_fedavg_ref_harsh-mild-a0.5_s0_DEV` |

Outages (emu/outages.py): recovery = rejoin -> the client's next accepted update.

| run | client | left at (s) | reason | down (s) | recovery (s) | re-send |
|---|---|---|---|---|---|---|
| add_th1.5_eps0.5 s0 | c1 | 169.7 | hb_timeout | 11.29 | 343.27 | none |
| add_th1.5_eps0.5 s0 | c2 | 290.4 | hb_timeout | 22.48 | none | none |
| add_th1.5_eps0.5 s0 | c3 | 440.6 | hb_timeout | 10.68 | none | none |
| add_th6.0_eps0.5 s0 | c1 | 169.4 | hb_timeout | 11.62 | 93.79 | none |
| add_th6.0_eps0.5 s0 | c2 | 290.2 | hb_timeout | 22.35 | 43.21 | none |
| add_th6.0_eps0.5 s0 | c3 | 439.0 | hb_timeout | 12.23 | none | none |
| fedavg_ref s0 | c1 | 170.8 | hb_timeout | 10.38 | 23.7 | rejected:stale |
| fedavg_ref s0 | c2 | 290.2 | hb_timeout | 23.64 | 79.42 | rejected:stale |
| fedavg_ref s0 | c3 | 438.8 | hb_timeout | 12.55 | 77.87 | none |

| run | tasks lost to outages per client (lost/tasks) |
|---|---|
| add_th1.5_eps0.5 s0 | c0: 0/44 c1: 0/13 c2: 0/2 c3: 0/1 |
| add_th6.0_eps0.5 s0 | c0: 0/31 c1: 0/19 c2: 0/8 c3: 0/2 |
| fedavg_ref s0 | c0: 0/11 c1: 1/11 c2: 1/10 c3: 1/11 |

![harsh](plot_harsh.png)

Accuracy vs cumulative traffic (MB down + up, all clients):

![harsh MB](plot_harsh_mb.png)

