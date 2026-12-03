# Target machine: requirements and setup

The final experiments and demo run on a PC other than the dev laptop. This page covers what
that machine needs and how to go from a fresh install to a passing Phase 0 check. Nothing
in the testbed hard-codes this laptop's hardware: CPU placement, quotas and memory limits
come from `scripts/host_profile.py` and per-host calibration.

## 1. Requirements

| | Minimum | Recommended | Why |
|---|---|---|---|
| OS | 64-bit Linux, cgroup v2 (Ubuntu 22.04+/24.04, Mint 21+/22, Debian 12+) | Ubuntu 24.04 LTS | netem/tbf + cgroup limits need a native Linux kernel |
| Docker | **Docker Engine** (rootful) from Docker's apt repo | same | Docker Desktop runs containers in a VM; the VM's CPU/network then distorts every measurement |
| CPU | 4 physical cores | **6+ physical cores** (or 6+ P-cores on hybrid Intel) | 1 core per client + 1 for server/OS keeps clients from competing |
| RAM | 8 GB with ≥ 3.5 GB available | 16 GB | dev measurement: ~0.55 GB peak per client process → ~2.75 GB for 4 clients + server, plus OS |
| Disk | 5 GB free on the root FS | 10 GB | torch-cpu image is 1.5 GB; dataset 30 MB; results grow per run |
| Kernel modules | `sch_netem`, `sch_tbf` (=m or =y) | + `ifb` | link emulation |
| Power | on AC | on AC, fixed performance profile | CPU frequency scaling changes what a quota is worth (Phase 0 §5c; on the dev laptop's power-saver profile a quota of 0.8 sometimes drops the clock from 2.3 to 1.0 GHz) |
| Network | internet for the first setup only | – | pulls images, pip wheels and the dataset; experiments are offline |

Windows or macOS targets are **not supported** as-is. If the target machine ends up
running Windows, use a native Linux install (dual boot or live USB with persistence), not
WSL2/Docker Desktop. If that's impossible, Phase 0 must be re-done on the VM, and the
report has to state that the measurements were taken inside a VM.

## 2. Setup from a fresh install

Commands marked *(sudo)* are for the person at the machine to run.

```bash
# (sudo) Docker Engine from Docker's official repo. Works on Ubuntu and Mint
# (Mint maps to its Ubuntu base via UBUNTU_CODENAME). For Debian, replace "ubuntu" with "debian".
sudo apt-get update && sudo apt-get install -y ca-certificates curl git python3
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${UBUNTU_CODENAME:-$VERSION_CODENAME} stable" | sudo tee /etc/apt/sources.list.d/docker.list
sudo apt-get update && sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin
sudo systemctl enable --now docker
# (sudo) optional: let your user run docker without sudo (root-equivalent access)
sudo usermod -aG docker "$USER"     # then log out and back in
```

If Docker is already installed but `docker info` fails, check for masked units
(`systemctl is-enabled docker`: `sudo systemctl unmask docker.service docker.socket
containerd.service`) and a stale rootless context (`docker context use default`).
Both happened on the dev laptop.

```bash
# Get the project (any location; NTFS works but the root FS is faster)
git clone <repo-url> fl6g && cd fl6g          # or copy the folder
bash scripts/phase0_all.sh                    # ~6 min; writes results/phase0_<hostname>.json
```

`phase0_all.sh` checks Docker, netem/tbf/ifb and cgroup limits, downloads Fashion-MNIST
(MD5-checked), builds the pinned torch image, benchmarks the CNN under the quotas, and
prints pass/fail checks plus warnings. Exit code 0 means every required check passed.

## 3. Before every experiment batch on the target machine

1. AC power on, unnecessary apps closed (browser, IDE indexers).
2. Fix the CPU frequency behaviour for the whole batch. Pick one and record it (each
   reverts on reboot or when changed back):
   - `powerprofilesctl set performance`, or
   - `echo 100 | sudo tee /sys/devices/system/cpu/intel_pstate/min_perf_pct` (intel_pstate) /
     `sudo cpupower frequency-set -g performance` (acpi-cpufreq, amd-pstate).
   Keep turbo in the same state for every arm.
3. Calibrate the CPU quotas on this host, with the frequency setup from step 2 active:
   `python3 -m emu.calibrate` (~10 min; add `--accept-warnings` if the placement warns).
   It writes `calibration/<fingerprint>.json`. The fingerprint covers host, power settings,
   image, cpusets and workload, so any change there means a new calibration; non-smoke
   runs refuse to start without a matching one. Commit the file. Check its `presets.*.ok`
   (every system preset within 5 % of its target slowdowns) and `warnings`.
4. Check `results/phase0_<hostname>.json` → `frequency_stable: true`, `memory.fits: true`.

## 4. What to send back once the target machine is known

Commit `results/phase0_<hostname>.json`:

```bash
git add -f results/phase0_$(hostname).json && git commit -m "Phase 0 on target host"
```

That file has the topology, RAM, Docker setup, check results and benchmark numbers that
the quota calibration and the experiment sizing (rounds, deadlines, link schedules) are based on.
