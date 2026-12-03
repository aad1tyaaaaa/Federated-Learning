# Progress log

One dated section per phase: goal, what was built, exact commands, measured numbers, what
failed or was skipped, deviations from the plan, and open questions for the planner.
Detailed reports live in `docs/`. Small result summaries are in `results/` (see `.gitignore`).

---

## Phase 0: bootstrap and environment check (2026-12-03)

**Goal:** bootstrap the repo, import the old research material, and verify that the
emulation approach (Docker Engine, netem/tbf, cgroup limits, PyTorch CPU) works.
Benchmark local training.

**Built**
- Repo at `/media/ved/Data/fl6g` (NTFS: `core.fileMode false`, AGENTS.md is a copy of
  CLAUDE.md, scripts run via `bash`/`python3`).
- `CLAUDE.md`/`AGENTS.md` (scope + rules), `README.md`, `docs/ARCHITECTURE.md` (draft), `.gitignore`.
- `research/`: LITERATURE_MATRIX.csv + M0-A host inventory copied verbatim from the old
  Capstone folder, which was left unmodified. `archive/old-capstone.zip` (old agent docs
  + RESEARCH_REVIEW.md). The old folder had no paper PDFs.
- Images: `docker/nettools.Dockerfile`, `docker/torch-cpu.Dockerfile` (torch 2.15.0+cpu, numpy 2.5.5).
- Host-agnostic tooling, added after the planner clarified that **the final experiments run on a
  different PC**: `scripts/host_profile.py` (topology/SMT/hybrid P-E detection, cpufreq,
  Docker mode, placement plan), `scripts/phase0_all.sh` (one-command check for any host)
  → `results/phase0_<hostname>.json` with 11 pass/fail checks, and `docs/TARGET_HOST.md`.

**Commands**
```bash
# user (sudo): Docker was already installed from download.docker.com (noble) but masked
sudo systemctl unmask docker.service docker.socket containerd.service
sudo systemctl enable --now containerd.service docker.socket docker.service
sudo usermod -aG docker ved
docker context use default
bash scripts/phase0_net.sh            # netem / tbf / ifb / cgroup readback
bash scripts/get_fmnist.sh            # Fashion-MNIST, MD5-checked
bash scripts/phase0_bench.sh          # CNN step time under quotas
bash scripts/phase0_all.sh            # all of the above, portable, with pass/fail
```

**Measured (dev laptop: i5-8300H 4C/8T, 7.6 GiB, power-saver profile)**
- netem `delay 100ms loss 2%`: RTT 0.10 → 100.16 ms, loss 3.0 % (n=500). tbf 10 Mbit → 9.47 Mbit/s.
  netem 50 ms + tbf 5 Mbit → 50.15 ms, 4.67 Mbit/s. ifb works inside containers.
- cgroups: `cpu.max 50000 100000`, `memory.max 536870912`, `cpuset.cpus.effective 0-1`: as requested.
- McMahan CNN (1.66 M params, **6.65 MB fp32 per transfer**), batch 32, 1 thread, pinned:
  66 ms/step at `--cpus 1.0`; 352 ms at 0.5; 772 ms at 0.25 (isolated). With 4 running at
  once (1.0/0.75/0.5/0.25), relative speed was 1 : 0.71 : 0.43 : 0.13.
- Memory: 490–548 MB peak RSS per client process. 4 clients + server ≈ 2.75 GB worst case.

**Failed / skipped**
- Quota → speed is nonlinear on this laptop: under power-saver, a throttled core drops
  from 2300 to 800–900 MHz. Quotas therefore must be calibrated per host with the CPU
  frequency fixed. Not fixed here (dev laptop only).
- First `lsmod`-based module check was wrong (modules were loaded); now reads `/proc/modules`.

**Deviations**
- Docker was already installed, so only unmask/enable was needed.
- Results under `results/` are git-ignored except small summaries (changed in Phase 1).

**Open questions for the planner**
- Target machine specs (OS, CPU/cores, RAM) are still unknown. `docs/TARGET_HOST.md` lists
  the requirements: native Linux + Docker Engine, ≥ 4 (ideally 6+) physical cores, ≥ 3.5 GB free RAM.
- Should the target run with turbo on (faster, more thermal variance) or off (stable)?
