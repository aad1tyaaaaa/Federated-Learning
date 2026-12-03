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

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the design and
[docs/PHASE0_REPORT.md](docs/PHASE0_REPORT.md) for host/environment verification.

## Status

- [x] Phase 0: repo bootstrap, host + Docker + netem + cgroup verification, CPU benchmark
- [ ] Phase 1: FL engine + FedAvg on the emulated testbed
- [ ] Phase 2+: methods per challenge, experiments, report

## Layout

```
CLAUDE.md / AGENTS.md   agent rules (AGENTS.md is a copy)
docs/                   architecture, reports
research/               literature matrix, host inventories, papers
archive/                frozen backup of the previous workspace
scripts/                environment checks and benchmarks (run with bash/python3)
results/  data/         git-ignored outputs and datasets
```

## Notes

The repo is on an NTFS drive: run scripts with `bash` / `python3`, don't rely on the
executable bit or symlinks.
