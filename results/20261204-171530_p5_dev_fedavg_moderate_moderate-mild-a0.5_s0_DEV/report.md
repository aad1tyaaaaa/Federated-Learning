# Run 20261204-171530_p5_dev_fedavg_moderate_moderate-mild-a0.5_s0_DEV

- label: **DEV**; scenario: network=moderate, system=mild, alpha=0.5; seed=0, data_seed=0
- eval set: **val**; stop: None; versions: None; wall clock:  s
- git: f74276469e dirty=False; calibration: 1394ca20b6ab (found)
- CPU: power profile power-saver, epp power, no_turbo 1; round timeout 206.4 s

| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |
|---|---|---|---|---|---|---|
| c0 | 1.0 | 0.990 | 78.85 | up[5ms±1.25 loss 1.0% 100Mbit] down[5ms±1.25 loss 1.0% 100Mbit] | 10.272 | 49.12/16.07 |
| c1 | 1.0 | 1.000 | 79.09 | up[10ms±2.5 loss 1.0% 50Mbit] down[10ms±2.5 loss 1.0% 50Mbit] | 20.641 | 20.83/18.87 |
| c2 | 2.0 | 0.500 | 158.56 | up[20ms±5.0 loss 1.0% 20Mbit] down[20ms±5.0 loss 1.0% 20Mbit] | 42.019 | 3.77/9.78 |
| c3 | 4.0 | 0.250 | 327.11 | up[40ms±10.0 loss 1.0% 10Mbit] down[40ms±10.0 loss 1.0% 10Mbit] | 86.327 | 7.13/5.24 |

## Counters and memory

- counters: None
- traffic: sent 0.0 MB, received 0.0 MB
- peak memory (MB): clients {}, server None

Warnings:
- server and tc sidecars share a physical core (SMT sibling or same CPU) with client(s) [0, 1, 2, 3]: those clients can run slower than calibrated; needs > 4 usable physical cores to avoid
- CPU power profile power-saver/epp power: not a fixed-frequency setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile
