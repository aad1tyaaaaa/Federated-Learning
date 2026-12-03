# Batch p3_tuning

Ledger: `ledger.csv` (6 attempts, 6 done, 0 failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).

## stable-homogeneous-a0.1

| cell | seed | area | final val acc | time to target (s) | versions | accepted | MB down (extras) | MB up (extras) | wall s | QC | run |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fedavg | 0 | 0.6990 | 0.8096 | 146.8149 | 45 | 180 | 1217.7 (0.0) | 1197.8 (0.0) | 603.243 | ok | `20261203-214801_p3_tuning_fedavg_stable-homogeneous-a0.1_s0_TUNING` |
| fedprox_mu0.001 | 0 | 0.6962 | 0.8050 | 150.4406 | 44 | 179 | 1197.8 (0.0) | 1191.1 (0.0) | 601.005 | ok | `20261203-213625_p3_tuning_fedprox_mu0.001_stable-homogeneous-a0.1_s0_TUNING` |
| fedprox_mu0.01 | 0 | 0.6960 | 0.7834 | 152.1085 | 43 | 175 | 1171.1 (0.0) | 1164.5 (0.0) | 601.004 | ok | `20261203-212449_p3_tuning_fedprox_mu0.01_stable-homogeneous-a0.1_s0_TUNING` |
| fedprox_mu0.1 | 0 | 0.6954 | 0.8024 | 147.9691 | 44 | 179 | 1197.8 (0.0) | 1197.8 (0.0) | 601.005 | ok | `20261203-221113_p3_tuning_fedprox_mu0.1_stable-homogeneous-a0.1_s0_TUNING` |
| fedprox_mu1 | 0 | 0.6528 | 0.7616 | 256.2423 | 44 | 178 | 1197.8 (0.0) | 1191.1 (0.0) | 601.004 | ok | `20261203-211315_p3_tuning_fedprox_mu1_stable-homogeneous-a0.1_s0_TUNING` |
| scaffold | 0 | 0.6491 | 0.7634 | 273.3439 | 24 | 97 | 1317.5 (658.7) | 1290.9 (645.4) | 601.005 | ok | `20261203-215939_p3_tuning_scaffold_stable-homogeneous-a0.1_s0_TUNING` |

![stable-homogeneous-a0.1](plot_stable-homogeneous-a0.1.png)

