# fl6g: Federated Learning and Edge Computing in 6G

Final-year BTech capstone. We take three open challenges from Duan et al., *"Combining
Federated Learning and Edge Computing Toward Ubiquitous Intelligence in 6G Network"*
(IEEE COMST 2023), and evaluate methods that paper cites, each implemented from its
original paper, on an emulated edge testbed:

| Challenge | Methods |
|---|---|
| Network instability / system dynamicity | SAFA, adaptive deadline (ADD), optional top-k / quantization |
| System heterogeneity | FedAsync, FedBuff, optional FedAT |
| Data heterogeneity | FedProx, SCAFFOLD, optional FedNova |
| Baseline | FedAvg |

## Testbed

Four Raspberry Pis are emulated by Docker containers on one laptop: 1 server + 4 clients,
real TCP, per-container CPU/memory limits, and `tc netem`/`tbf` link shaping driven by a
time-based scheduler. The FL engine is our own small asyncio + PyTorch implementation, so
sync, async and semi-async strategies all run on the same server code.

The testbed is **host-agnostic**: development happens on a laptop, but the final
experiments run on a different PC. CPU placement, quotas and memory limits are derived
from the machine the experiments run on (`scripts/host_profile.py` + calibration), never
hard-coded.

- New machine: [docs/TARGET_HOST.md](docs/TARGET_HOST.md), then `bash scripts/phase0_all.sh`
- Design: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- Dev-laptop baseline: [docs/PHASE0_REPORT.md](docs/PHASE0_REPORT.md)

## Status

- [x] Phase 0 (dev laptop): repo bootstrap, Docker + netem + cgroup verification, CPU benchmark
- [ ] Phase 0 (target machine): `bash scripts/phase0_all.sh` once the PC is available
- [x] Phase 1: FL engine + FedAvg on the emulated testbed (dev laptop smoke run)
- [x] Phase 2: emulation layer: per-task timing, CPU calibration, timeline scheduler
      (link changes, Gilbert-Elliott, sleep/blackhole/crash), scenario presets
- [x] Phase 3: data-heterogeneity methods FedProx, SCAFFOLD, FedNova (+ `fedavg_wait`
      baseline), run metrics, batch runner with host-load QC, dev tuning (mu = 0.001 frozen) and comparison (DEV, not for the report)
- [ ] Phase 4+: system heterogeneity / dynamicity methods, target-host experiments, report

## Running

```bash
# build the image once per host (torch CPU + tc/iperf3 + matplotlib)
docker build -t fl6g-torch:p1 -f docker/torch-cpu.Dockerfile docker
bash scripts/get_fmnist.sh
# tests (inside the image; the link/orchestrator tests also run on the host)
docker run --rm -v "$PWD:/app" -w /app fl6g-torch:p1 python -m unittest discover -s tests -t .
# once per host / power profile / image: CPU quotas for the device profiles 1x 2x 4x 8x
python3 -m emu.calibrate [--accept-warnings]      # -> calibration/<fingerprint>.json
# one experiment = scenario presets (network, system, data) + method + seed
#   -> results/<timestamp>_<name>_<network>-<system>-a<alpha>_s<seed>/ (report.md, plot.png, ...)
python3 -m emu.orchestrator configs/phase2_stable_mild_a0.5.toml [--seed N] [--accept-warnings]
# a batch of (config, seed) cells, one at a time, resumable -> results/batches/<name>/
python3 -m emu.batch configs/batches/p3_tuning.toml [--accept-warnings]
python3 -m emu.freeze results/batches/p3_tuning     # -> configs/frozen.toml
```

Presets (`emu/presets.py`): network `stable | moderate | harsh`, system
`homogeneous | mild | severe` (target slowdowns 1:1:1:1, 1:1:2:4, 1:2:4:8), data
alpha `100 | 0.5 | 0.1`. A config without calibration must say `smoke = true` and is
labelled SMOKE.

## Layout

```
CLAUDE.md / AGENTS.md   agent rules (AGENTS.md is a copy)
docs/                   architecture, reports
research/               literature matrix, host inventories, papers
archive/                frozen backup of the previous workspace
fl/                     FL engine: protocol, server, client, strategies/, data, train, plot
emu/                    host side: host_profile (placement), calibrate, presets, links (tc),
                        timeline (scheduler), runlength (round-time model), orchestrator, report
calibration/            per-host CPU calibrations (<fingerprint>.json, tracked)
configs/                experiment TOML files
tests/                  unittest suite
scripts/                environment checks and benchmarks (run with bash/python3)
results/  data/         git-ignored outputs and datasets
```

## Notes

The repo is on an NTFS drive: run scripts with `bash` / `python3`, don't rely on the
executable bit or symlinks.
