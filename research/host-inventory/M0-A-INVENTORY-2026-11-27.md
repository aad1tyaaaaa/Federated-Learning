# M0-A read-only inventory

Captured at 2026-11-27 18:28:35 UTC. Values are a single point-in-time snapshot of the development computer. The final demonstration host is unknown. This report does not establish a minimum supported host.

## Host

| Item | Observation |
| --- | --- |
| OS and kernel | Linux Mint 22.3, Linux 7.0.0-43-generic |
| Architecture | x86-64 |
| CPU | Intel Core i5-8300H, 4 cores and 8 logical CPUs |
| RAM | 8,154,873,856 bytes total, 1,510,400,000 bytes available |
| Swap | 2,147,479,552 bytes total, 1,826,557,952 bytes used, 320,921,600 bytes free |
| Workspace storage | FUSE-backed NTFS, 412,495,101,952 bytes available |
| Root and /var/lib storage | ext4, 67,183,112,192 bytes available |
| Container runtime | Docker, Compose and Podman were not found on PATH |
| Cgroups | cgroup v2, with CPU, cpuset, memory and other controllers listed |
| Traffic control | `tc` and `ip` are installed; NetEm, TBF and IFB modules are present on disk. No qdisc permissions or runtime behavior were tested. |

## Candidate artifact availability

Official CPU wheel indexes list PyTorch 2.15.0 CPython 3.12 wheels for both x86-64 and aarch64, and TorchVision 0.29.2 CPU wheels for both architectures. Flower 1.45.0 PyPI metadata lists Python 3.12 support. This verifies artifact listings and declared interpreter metadata only. The exact Python patch, base-image manifest, complete transitive lock and runtime compatibility are unresolved. No artifact was downloaded.

Sources: [PyTorch CPU index](https://download.pytorch.org/whl/cpu/torch/) · [TorchVision CPU index](https://download.pytorch.org/whl/cpu/torchvision/) · [Flower 1.45.0 PyPI metadata](https://pypi.org/project/flwr/1.45.0/) · [Python official image tags](https://hub.docker.com/_/python).

## Boundary and result

PROGRESS.md contains a dated readiness statement for M0-A only. It does not contain dated team approval for M0-B, project-local downloads or disposable runtime construction. There is no explicit approval for a privileged qdisc probe. Per the supplied approval gate, stop after this read-only inventory. Do not download artifacts, install packages, construct containers, request elevation, run probes, or change host configuration.

Desktop Commander Remote reported that no device was online. To finish this read-only inventory, OS metadata was collected locally with read-only commands. No host settings, packages, containers, network rules or qdiscs were changed.

Machine-readable companion: [docs/m0a-inventory-2026-11-27.json](m0a-inventory-2026-11-27.json).
