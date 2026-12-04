# Batch p55_add_check

Ledger: `ledger.csv` (4 attempts, 3 done, 1 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## harsh

| cell | seed | area | final val acc | time to target (s) | MB to target | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | probe MB | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add_th1.5_eps0.5 | 0 | 0.4724 | 0.6470 | censored | censored | 38 | 38 | c0:35 c1:2 c2:1 | 0.0/0/0 | 411.3 (0.0) | 391.4 (0.0) | 64.01 | 601.008 | host-disturbed: 7/34 tasks > 1.25x per-client p25 compute/step (c0:7) | `20261204-183847_p55_add_check_add_th1.5_eps0.5_harsh-mild-a0.5_s0_DEV` |
| add_th6.0_eps0.5 | 0 | 0.5029 | 0.6944 | censored | censored | 23 | 31 | c0:21 c1:7 c2:1 c3:2 | 0.0/0/0 | 348.3 (0.0) | 348.3 (0.0) | 17.84 | 601.007 | host-disturbed: 5/26 tasks > 1.25x per-client p25 compute/step (c0:5) | `20261204-180350_p55_add_check_add_th6.0_eps0.5_harsh-mild-a0.5_s0_DEV` |
| fedavg_ref | 0 | 0.4942 | 0.7028 | 586.8032 | 505.79 | 10 | 28 | c0:10 c1:9 c2:8 c3:1 | 0.0/0/0 | 272.9 (0.0) | 246.2 (0.0) | 0 | 601.006 | host-disturbed: 3/24 tasks > 1.25x per-client p25 compute/step (c2:3) | `20261204-181528_p55_add_check_fedavg_ref_harsh-mild-a0.5_s0_DEV` |

Outages (emu/outages.py): recovery = rejoin -> the client's next accepted update.

| run | client | left at (s) | reason | down (s) | recovery (s) | re-send |
|---|---|---|---|---|---|---|
| add_th1.5_eps0.5 s0 | c1 | 170.9 | hb_timeout | 10.05 | 14.47 | none |
| add_th1.5_eps0.5 s0 | c2 | 289.6 | hb_timeout | 23.27 | 109.07 | none |
| add_th1.5_eps0.5 s0 | c3 | 440.8 | hb_timeout | 10.39 | none | none |
| add_th6.0_eps0.5 s0 | c1 | 171.4 | hb_timeout | 9.66 | 141.07 | none |
| add_th6.0_eps0.5 s0 | c2 | 290.7 | hb_timeout | 19.72 | 283.18 | none |
| add_th6.0_eps0.5 s0 | c3 | 440.3 | hb_timeout | 10.76 | none | none |
| fedavg_ref s0 | c1 | 171.7 | hb_timeout | 9.46 | 21.51 | rejected:stale |
| fedavg_ref s0 | c2 | 290.6 | hb_timeout | 21.45 | 83.17 | rejected:stale |
| fedavg_ref s0 | c3 | 442.3 | hb_timeout | 9.07 | 74.93 | none |

| run | tasks lost to outages per client (lost/tasks) |
|---|---|
| add_th1.5_eps0.5 s0 | c0: 0/44 c1: 1/10 c2: 0/3 |
| add_th6.0_eps0.5 s0 | c0: 0/25 c1: 0/14 c2: 0/7 c3: 0/5 |
| fedavg_ref s0 | c0: 0/11 c1: 1/11 c2: 1/10 c3: 1/11 |

![harsh](plot_harsh.png)

Accuracy vs cumulative traffic (MB down + up, all clients):

![harsh MB](plot_harsh_mb.png)

