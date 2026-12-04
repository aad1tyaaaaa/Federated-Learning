# Batch p5_tuning

Ledger: `ledger.csv` (12 attempts, 10 done, 2 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## harsh

| cell | seed | area | final val acc | time to target (s) | MB to target | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| add_th0.4_eps0.1 | 0 | 0.4567 | 0.6032 | censored | censored | 21 | 21 | c0:17 c1:2 c2:2 | 0.0/0/0 | 326.1 (0.0) | 326.1 (0.0) | 601.007 | host-disturbed: 2/16 tasks > 1.25x per-client p25 compute/step (c0:2) | `20261204-150642_p5_tuning_add_th0.4_eps0.1_harsh-mild-a0.5_s0_TUNING` |
| add_th0.4_eps0.5 | 0 | 0.5188 | 0.6244 | censored | censored | 41 | 41 | c0:36 c1:4 c2:1 | 0.0/0/0 | 379.3 (0.0) | 366.0 (0.0) | 601.008 | host-disturbed: 15/35 tasks > 1.25x per-client p25 compute/step (c0:15) | `20261204-140818_p5_tuning_add_th0.4_eps0.5_harsh-mild-a0.5_s0_TUNING` |
| add_th0.4_eps1.0 | 0 | 0.4673 | 0.5636 | censored | censored | 41 | 41 | c0:40 c1:1 | 0.0/0/0 | 379.3 (0.0) | 372.7 (0.0) | 601.007 | host-disturbed: 8/39 tasks > 1.25x per-client p25 compute/step (c0:8) | `20261204-134501_p5_tuning_add_th0.4_eps1.0_harsh-mild-a0.5_s0_TUNING` |
| add_th1.5_eps0.1 | 0 | 0.4511 | 0.6336 | censored | censored | 23 | 24 | c0:17 c1:5 c2:2 | 0.0/0/0 | 326.1 (0.0) | 319.4 (0.0) | 601.007 | host-disturbed: 4/20 tasks > 1.25x per-client p25 compute/step (c0:4) | `20261204-141956_p5_tuning_add_th1.5_eps0.1_harsh-mild-a0.5_s0_TUNING` |
| add_th1.5_eps0.5 | 0 | 0.4810 | 0.6842 | censored | censored | 39 | 40 | c0:37 c1:1 c2:2 | 0.0/0/0 | 386.0 (0.0) | 372.7 (0.0) | 601.008 | host-disturbed: 9/36 tasks > 1.25x per-client p25 compute/step (c0:9) | `20261204-135639_p5_tuning_add_th1.5_eps0.5_harsh-mild-a0.5_s0_TUNING` |
| add_th1.5_eps1.0 | 0 | 0.5179 | 0.6008 | censored | censored | 37 | 40 | c0:34 c1:6 | 0.0/0/0 | 372.7 (0.0) | 359.4 (0.0) | 601.006 | host-disturbed: 8/38 tasks > 1.25x per-client p25 compute/step (c0:8) | `20261204-145504_p5_tuning_add_th1.5_eps1.0_harsh-mild-a0.5_s0_TUNING` |
| fedavg_ref | 0 | 0.4972 | 0.7032 | 590.9117 | 505.79 | 10 | 27 | c0:10 c1:9 c2:7 c3:1 | 0.0/0/0 | 266.2 (0.0) | 246.2 (0.0) | 601.004 | host-disturbed: 4/23 tasks > 1.25x per-client p25 compute/step (c0:1 c2:3) | `20261204-133320_p5_tuning_fedavg_ref_harsh-mild-a0.5_s0_TUNING` |
| safa_tau2 | 0 | 0.5873 | 0.6842 | censored | censored | 26 | 50 | c0:22 c1:19 c2:9 | 0.38/1/1 | 472.5 (0.0) | 419.2 (0.0) | 601.008 | ok | `20261204-132142_p5_tuning_safa_tau2_harsh-mild-a0.5_s0_TUNING` |
| safa_tau3 | 0 | 0.5847 | 0.7118 | 577.4149 | 871.75 | 28 | 60 | c0:24 c1:19 c2:14 c3:3 | 0.483/2/2 | 472.5 (0.0) | 432.6 (0.0) | 601.007 | ok | `20261204-151821_p5_tuning_safa_tau3_harsh-mild-a0.5_s0_TUNING` |
| safa_tau5 | 0 | 0.5780 | 0.7284 | 511.0122 | 758.63 | 29 | 63 | c0:24 c1:20 c2:13 c3:6 | 0.683/3/4 | 472.5 (0.0) | 425.9 (0.0) | 601.005 | ok | `20261204-152959_p5_tuning_safa_tau5_harsh-mild-a0.5_s0_TUNING` |

Outages (emu/outages.py): recovery = rejoin -> the client's next accepted update.

| run | client | left at (s) | reason | down (s) | recovery (s) | re-send |
|---|---|---|---|---|---|---|
| add_th0.4_eps0.1 s0 | c1 | 170.9 | hb_timeout | 10.22 | 133.44 | none |
| add_th0.4_eps0.1 s0 | c2 | 290.9 | hb_timeout | 21.31 | none | none |
| add_th0.4_eps0.1 s0 | c3 | 440.1 | hb_timeout | 11.17 | none | none |
| add_th0.4_eps0.5 s0 | c1 | 112.0 | hb_timeout | 67.94 | 366.02 | none |
| add_th0.4_eps0.5 s0 | c2 | 290.1 | hb_timeout | 21.51 | none | none |
| add_th0.4_eps0.5 s0 | c3 | 438.7 | hb_timeout | 12.4 | none | none |
| add_th0.4_eps1.0 s0 | c1 | 169.5 | hb_timeout | 11.53 | 383.45 | none |
| add_th0.4_eps1.0 s0 | c2 | 289.4 | hb_timeout | 22.39 | none | none |
| add_th0.4_eps1.0 s0 | c3 | 439.9 | hb_timeout | 11.23 | none | none |
| add_th1.5_eps0.1 s0 | c1 | 171.3 | hb_timeout | 9.82 | 95.72 | none |
| add_th1.5_eps0.1 s0 | c2 | 289.1 | hb_timeout | 24.54 | 101.39 | none |
| add_th1.5_eps0.1 s0 | c3 | 440.0 | hb_timeout | 11.3 | none | none |
| add_th1.5_eps0.5 s0 | c1 | 169.9 | hb_timeout | 11.11 | 369.93 | none |
| add_th1.5_eps0.5 s0 | c2 | 290.7 | hb_timeout | 24.84 | 252.9 | none |
| add_th1.5_eps0.5 s0 | c3 | 439.4 | hb_timeout | 11.63 | none | none |
| add_th1.5_eps1.0 s0 | c1 | 170.8 | hb_timeout | 10.19 | 82.8 | none |
| add_th1.5_eps1.0 s0 | c2 | 290.4 | hb_timeout | 22.16 | none | none |
| add_th1.5_eps1.0 s0 | c3 | 438.7 | hb_timeout | 12.44 | none | none |
| fedavg_ref s0 | c1 | 172.0 | hb_timeout | 9.03 | 22.21 | rejected:stale |
| fedavg_ref s0 | c2 | 290.0 | hb_timeout | 23.38 | 81.02 | rejected:stale |
| fedavg_ref s0 | c3 | 440.6 | hb_timeout | 10.65 | 79.12 | none |
| safa_tau2 s0 | c1 | 169.3 | hb_timeout | 11.61 | 8.56 | none |
| safa_tau2 s0 | c2 | 290.2 | hb_timeout | 23.28 | 64.11 | none |
| safa_tau2 s0 | c3 | 441.4 | hb_timeout | 9.88 | none | none |
| safa_tau3 s0 | c1 | 171.0 | hb_timeout | 10.14 | 11.71 | none |
| safa_tau3 s0 | c2 | 290.6 | hb_timeout | 23.24 | 28.0 | none |
| safa_tau3 s0 | c3 | 442.0 | hb_timeout | 9.34 | 108.78 | none |
| safa_tau5 s0 | c1 | 170.7 | hb_timeout | 10.28 | 7.17 | none |
| safa_tau5 s0 | c2 | 289.1 | hb_timeout | 22.61 | 29.05 | none |
| safa_tau5 s0 | c3 | 440.7 | hb_timeout | 10.44 | 59.81 | none |

| run | tasks lost to outages per client (lost/tasks) |
|---|---|
| add_th0.4_eps0.1 s0 | c0: 0/32 c1: 0/10 c2: 0/7 c3: 0/1 |
| add_th0.4_eps0.5 s0 | c0: 0/43 c1: 0/12 c2: 0/2 c3: 0/1 |
| add_th0.4_eps1.0 s0 | c0: 0/47 c1: 0/7 c2: 0/2 c3: 0/1 |
| add_th1.5_eps0.1 s0 | c0: 0/30 c1: 0/15 c2: 0/3 c3: 0/1 |
| add_th1.5_eps0.5 s0 | c0: 0/45 c1: 0/8 c2: 0/4 c3: 0/1 |
| add_th1.5_eps1.0 s0 | c0: 0/40 c1: 0/13 c2: 0/3 c3: 0/1 |
| fedavg_ref s0 | c0: 0/11 c1: 1/11 c2: 1/10 c3: 1/11 |
| safa_tau2 s0 | c0: 0/23 c1: 1/21 c2: 1/14 c3: 1/14 |
| safa_tau3 s0 | c0: 0/25 c1: 1/21 c2: 1/16 c3: 1/11 |
| safa_tau5 s0 | c0: 0/25 c1: 1/22 c2: 1/15 c3: 1/9 |

![harsh](plot_harsh.png)

Accuracy vs cumulative traffic (MB down + up, all clients):

![harsh MB](plot_harsh_mb.png)

