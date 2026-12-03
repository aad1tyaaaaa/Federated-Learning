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
- [ ] Phase 2+: methods per challenge, experiments, report

## Running

```bash
# build the image once per host (torch CPU + tc/iperf3 + matplotlib)
docker build -t fl6g-torch:p1 -f docker/torch-cpu.Dockerfile docker
bash scripts/get_fmnist.sh
# tests (inside the image; the link/orchestrator tests also run on the host)
docker run --rm -v "$PWD:/app" -w /app fl6g-torch:p1 python -m unittest discover -s tests -t .
# one experiment -> results/<timestamp>_<name>_s<seed>/
python3 -m emu.orchestrator configs/phase1_fedavg_smoke.toml [--seed N] [--accept-warnings]
```

## Layout

```
CLAUDE.md / AGENTS.md   agent rules (AGENTS.md is a copy)
docs/                   architecture, reports
research/               literature matrix, host inventories, papers
archive/                frozen backup of the previous workspace
fl/                     FL engine: protocol, server, client, strategies/, data, train, plot
emu/                    host side: host_profile (placement), links (tc), orchestrator
configs/                experiment TOML files
tests/                  unittest suite
scripts/                environment checks and benchmarks (run with bash/python3)
results/  data/         git-ignored outputs and datasets
```

## Notes

The repo is on an NTFS drive: run scripts with `bash` / `python3`, don't rely on the
executable bit or symlinks.
