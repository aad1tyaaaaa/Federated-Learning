# Batch p4_dev

Ledger: `ledger.csv` (10 attempts, 10 done, 0 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## mild

| cell | seed | area | final val acc | time to target (s) | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fedasync_mild | 0 | 0.7369 | 0.8210 | 136.2521 | 379 | 379 | c0:169 c1:131 c2:53 c3:26 | 2.963/13/15 | 2548.5 (0.0) | 2521.9 (0.0) | 603.852 | ok | `20261204-045555_p4_dev_fedasync_mild_stable-mild-a0.5_s0_DEV` |
| fedat_mild | 0 | 0.5415 | 0.7260 | 476.0839 | 145 | 294 | c0:123 c1:123 c2:24 c3:24 | 0.752/5/6 | 1982.9 (0.0) | 1956.3 (0.0) | 604.086 | ok | `20261204-050737_p4_dev_fedat_mild_stable-mild-a0.5_s0_DEV` |
| fedavg_mild | 0 | 0.6321 | 0.7820 | 267.4162 | 21 | 84 | c0:21 c1:21 c2:21 c3:21 | 0.0/0/0 | 585.6 (0.0) | 559.0 (0.0) | 602.65 | ok | `20261204-042043_p4_dev_fedavg_mild_stable-mild-a0.5_s0_DEV` |
| fedavg_wait_mild | 0 | 0.6345 | 0.7820 | 264.1141 | 21 | 86 | c0:22 c1:22 c2:21 c3:21 | 0.0/0/0 | 585.6 (0.0) | 572.3 (0.0) | 601.006 | ok | `20261204-053102_p4_dev_fedavg_wait_mild_stable-mild-a0.5_s0_DEV` |
| fedbuff_mild | 0 | 0.7613 | 0.8190 | 76.2986 | 199 | 399 | c0:178 c1:139 c2:55 c3:27 | 1.489/6/8 | 2681.6 (0.0) | 2655.0 (0.0) | 603.943 | ok | `20261204-054239_p4_dev_fedbuff_mild_stable-mild-a0.5_s0_DEV` |

![mild](plot_mild.png)

## severe

| cell | seed | area | final val acc | time to target (s) | versions | accepted | accepted per client | staleness mean/p95/max | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fedasync_severe | 0 | 0.6972 | 0.7970 | 146.2228 | 308 | 308 | c0:171 c1:84 c2:36 c3:17 | 2.958/15/23 | 2076.1 (0.0) | 2049.5 (0.0) | 603.834 | host-disturbed: 33/304 tasks > 1.25x per-client p25 turnaround (c0:33) | `20261204-051918_p4_dev_fedasync_severe_stable-severe-a0.5_s0_DEV` |
| fedat_severe | 0 | 0.4652 | 0.6938 | 569.9453 | 90 | 185 | c0:77 c1:76 c2:16 c3:16 | 0.724/5/5 | 1251.0 (0.0) | 1231.1 (0.0) | 603.65 | ok | `20261204-043223_p4_dev_fedat_severe_stable-severe-a0.5_s0_DEV` |
| fedavg_severe | 0 | 0.5612 | 0.7312 | 414.8061 | 13 | 54 | c0:14 c1:14 c2:13 c3:13 | 0.0/0/0 | 372.7 (0.0) | 359.4 (0.0) | 601.004 | ok | `20261204-055420_p4_dev_fedavg_severe_stable-severe-a0.5_s0_DEV` |
| fedavg_wait_severe | 0 | 0.5627 | 0.7312 | 413.6344 | 13 | 54 | c0:14 c1:14 c2:13 c3:13 | 0.0/0/0 | 372.7 (0.0) | 359.4 (0.0) | 601.004 | ok | `20261204-060603_p4_dev_fedavg_wait_severe_stable-severe-a0.5_s0_DEV` |
| fedbuff_severe | 0 | 0.7414 | 0.8336 | 96.7658 | 161 | 323 | c0:176 c1:91 c2:37 c3:19 | 1.486/7/12 | 2175.9 (0.0) | 2149.3 (0.0) | 604.489 | host-disturbed: 44/319 tasks > 1.25x per-client p25 turnaround (c0:44) | `20261204-044408_p4_dev_fedbuff_severe_stable-severe-a0.5_s0_DEV` |

![severe](plot_severe.png)

