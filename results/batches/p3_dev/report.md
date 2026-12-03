# Batch p3_dev

Ledger: `ledger.csv` (17 attempts, 12 done, 5 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## alpha0.1

| cell | seed | area | final val acc | time to target (s) | versions | accepted | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fedavg_a0.1 | 0 | 0.6971 | 0.8068 | 148.238 | 42 | 171 | 1144.5 (0.0) | 1137.9 (0.0) | 601.01 | host-disturbed: 16/41 rounds > 1.07x 13.2 s | `20261203-230310_p3_dev_fedavg_a0.1_stable-homogeneous-a0.1_s0_DEV` |
| fednova_a0.1 | 0 | 0.6977 | 0.8062 | 148.3061 | 44 | 179 | 1197.8 (0.0) | 1191.1 (0.0) | 601.005 | ok | `20261203-224000_p3_dev_fednova_a0.1_stable-homogeneous-a0.1_s0_DEV` |
| fedprox_a0.1 | 0 | 0.6972 | 0.8050 | 148.8018 | 44 | 179 | 1197.8 (0.0) | 1191.1 (0.0) | 601.004 | ok | `20261204-002506_p3_dev_fedprox_a0.1_stable-homogeneous-a0.1_s0_DEV` |
| scaffold_a0.1 | 0 | 0.6493 | 0.7634 | 272.9187 | 24 | 98 | 1317.5 (658.7) | 1304.2 (652.0) | 601.004 | ok | `20261203-235005_p3_dev_scaffold_a0.1_stable-homogeneous-a0.1_s0_DEV` |

![alpha0.1](plot_alpha0.1.png)

## alpha0.5

| cell | seed | area | final val acc | time to target (s) | versions | accepted | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fedavg_a0.5 | 0 | 0.7236 | 0.8080 | 123.0541 | 44 | 177 | 1197.8 (0.0) | 1177.8 (0.0) | 601.007 | ok | `20261204-011822_p3_dev_fedavg_a0.5_stable-homogeneous-a0.5_s0_DEV` |
| fednova_a0.5 | 0 | 0.7249 | 0.8092 | 121.2551 | 44 | 179 | 1197.8 (0.0) | 1191.1 (0.0) | 601.004 | ok | `20261203-222824_p3_dev_fednova_a0.5_stable-homogeneous-a0.5_s0_DEV` |
| fedprox_a0.5 | 0 | 0.7226 | 0.8084 | 123.9642 | 44 | 176 | 1197.8 (0.0) | 1171.2 (0.0) | 602.537 | ok | `20261204-005503_p3_dev_fedprox_a0.5_stable-homogeneous-a0.5_s0_DEV` |
| scaffold_a0.5 | 0 | 0.6749 | 0.7962 | 201.2922 | 24 | 96 | 1304.2 (652.0) | 1277.6 (638.7) | 603.109 | ok | `20261204-010643_p3_dev_scaffold_a0.5_stable-homogeneous-a0.5_s0_DEV` |

![alpha0.5](plot_alpha0.5.png)

## alpha100

| cell | seed | area | final val acc | time to target (s) | versions | accepted | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fedavg_a100 | 0 | 0.7638 | 0.8412 | 81.3124 | 45 | 180 | 1217.7 (0.0) | 1197.8 (0.0) | 601.707 | ok | `20261203-225134_p3_dev_fedavg_a100_stable-homogeneous-a100_s0_DEV` |
| fednova_a100 | 0 | 0.7558 | 0.8504 | 91.3125 | 43 | 175 | 1171.1 (0.0) | 1164.5 (0.0) | 601.007 | host-disturbed: 9/42 rounds > 1.07x 13.2 s | `20261203-233824_p3_dev_fednova_a100_stable-homogeneous-a100_s0_DEV` |
| fedprox_a100 | 0 | 0.7619 | 0.8502 | 82.7138 | 43 | 173 | 1171.1 (0.0) | 1157.9 (0.0) | 601.005 | ok | `20261204-014133_p3_dev_fedprox_a100_stable-homogeneous-a100_s0_DEV` |
| scaffold_a100 | 0 | 0.7051 | 0.8176 | 151.6766 | 23 | 95 | 1277.6 (638.7) | 1264.3 (632.1) | 601.005 | ok | `20261204-003644_p3_dev_scaffold_a100_stable-homogeneous-a100_s0_DEV` |

![alpha100](plot_alpha100.png)

