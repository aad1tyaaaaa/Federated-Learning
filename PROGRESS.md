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

---

## Phase 1: FL engine + FedAvg end to end (2026-12-03)

**Goal:** our own event-driven FL engine (not Flower) running FedAvg over real TCP
between 1 server + 4 client containers, with per-client CPU/memory limits and link
emulation verified before training. Accuracy is plotted against wall-clock time.
*Scope note:* started on the user's "go ahead" in chat, without a pasted planner prompt.
Phase 2 waits for a prompt.

**Built**
- `fl/protocol.py`: frames = u32 length + u32 header length + JSON header + raw tensor
  bytes (dtype whitelist, 512 MiB cap, no pickle).
- `fl/server.py`: one asyncio server. Strategies decide when to aggregate (`fl/strategies/base.py`
  documents the API). The server rejects and logs `unknown_task`, `wrong_client`,
  `duplicate`, `late` (deadline/expired/cancelled), `version_mismatch` and `bad_shape`, plus
  strategy-specific reasons (FedAvg: `stale`). It also handles deadlines, disconnects,
  per-(client, round) seeds, evaluation in a worker thread timestamped at commit time,
  `events.jsonl`, `eval.csv` and `summary.json`.
- `fl/strategies/fedavg.py`: McMahan 2017 Alg. 1 (C fraction, E epochs or fixed steps,
  n_k-weighted average over returned clients). It sums in client-id order so seeded runs
  are bit-identical.
- `fl/client.py` (reconnects, trains in a worker thread, reports cgroup memory/throttling
  at exit), `fl/data.py` (Dirichlet per class, Hsu 2019; cached shards), `fl/train.py`,
  `fl/plot.py` (accuracy vs wall clock and vs version, plus a per-client task timeline).
- `emu/orchestrator.py`: host profile → placement → shards → network → containers
  (`--cpuset-cpus`/`--cpus`/`--memory` = `--memory-swap`) → links → verification →
  start gate → wait → logs/manifest/plot → cleanup. `emu/links.py`: uplink netem/tbf on
  `eth0`, downlink on `ifb0` (u32 redirect), all inside client containers.
- Image `fl6g-torch:p1` (adds iproute2 6.15, iperf3 3.18, matplotlib 3.11.2).
- Tests: 21 (`tests/`): protocol, partitioning, weighted average, every rejection reason,
  deadline/disconnect handling, links, and an in-process TCP run that must be bit-identical across two seeded runs.

**Commands**
```bash
docker build -t fl6g-torch:p1 -f docker/torch-cpu.Dockerfile docker
docker run --rm -v "$PWD:/app" -w /app fl6g-torch:p1 python -m unittest discover -s tests -t .   # 21 OK
python3 -m emu.orchestrator configs/phase1_fedavg_smoke.toml --accept-warnings
```

**Smoke config:** FedAvg, 8 rounds, C=1, 50 local steps, batch 32, lr 0.05, α=0.5 (client
sizes 8605 / 21298 / 16778 / 13319). Clients: speed 1.0 / 0.75 / 0.5 / 0.25 (used directly as
`--cpus`, uncalibrated). Links: none / 10 ms each way / 25 ms + 20 Mbit / 50 ms + 1 % uplink
loss + 5 Mbit up, 10 Mbit down.

**Measured (dev laptop, power-saver; run `results/20261203-150731_fedavg_smoke_s0`, commit `ae0c969`)**
- Verification, all passed: RTT 0.11 / 20.21 / 50.25 / 100.24 ms (expected 0/20/50/100).
  UDP limiter 19.16↑/19.44↓ (20 Mbit) and 4.73↑ (5 Mbit × 0.99 loss)/9.73↓ (10 Mbit).
  TCP got only 2.37–3.38 Mbit/s on the lossy 5 Mbit uplink. cgroups read back exactly
  (`cpu.max` 100000/75000/50000/25000 per 100000, `memory.max` 805306368, swap 0, cpusets 0–3; server 4–7).
- Accuracy (identical in all three runs with seed 0): 0.163 → 0.391 → 0.561 → 0.676 →
  0.724 → 0.733 → 0.739 → 0.739 → **0.759** at version 8, after **534 s** of wall clock.
- Round time 59–72 s, set by client c3 (median training 29.7 s, turnaround 66.9 s, so
  ~37 s waiting on communication). c0/c1 turnaround ~6 s, c2 18 s.
- Throttling over the run: c1 13 s, c2 60 s, c3 222 s. Peak memory: clients 300–339 MB,
  server 544 MB (≈ 1.8 GB total).
- Traffic: 32 × 6.65 MB each way = 212.9 MB sent and received. No rejections, no expiries.
- Determinism: three runs (two from uncommitted code, one at `ae0c969`) produced the same
  accuracy and loss at every version. Wall clock varied 518–554 s (±4 %).

**Failed / fixed during the phase**
- The first link check failed on c3: TCP iperf3 gave 3.84 of 5 Mbit. That's TCP under 1 %
  loss/100 ms RTT, not a tbf error. Now verified with UDP at 2× the rate (±15 % of rate ×
  (1−loss)); TCP is recorded for information.
- Aggregation in arrival order produced ~1e-8 differences between seeded runs. Fixed by sorting by client id.
- `bytes_sent` race (`+= await`) under-counted concurrent sends (86 MB instead of 213 MB). Fixed and tested.
- Protocol test deadlocked (4 MB through a socketpair without a concurrent reader). Test fixed.
- The run manifest marked itself `dirty` because of its own new `results/` directory
  (`dirty_files` lists only that directory). Fixed after the run: `git_info` excludes `results/`.

**Skipped / deviations**
- Quotas are uncalibrated (`speed` used as `--cpus`). Calibration (`emu/calibrate.py`) is
  not built yet. The laptop is in power-saver, so these numbers are dev-only.
- Smoke run uses fixed local steps instead of E epochs, to keep it short. The epoch path
  (`local_epochs`) is implemented but **not yet exercised** by a test or a run.
- No timeline scheduler yet (link changes / pause / kill over time). Links are static per run.
- FedAvg with dropouts: the paper assumes every client returns. Our engine cancels a
  disconnected client's task and aggregates over the updates that arrived (documented in `fedavg.py`).
- Placement warning on this laptop (4 cores for 4 clients; server shares SMT siblings) → `--accept-warnings`.

**Open questions for the planner**
1. FedAvg baseline protocol for experiments: E local epochs (paper; unequal work across
   clients of different sizes) or a fixed number of local steps (equal work)?
2. FedAvg when a selected client never returns: aggregate over arrivals after a deadline
   (current option), or wait indefinitely (paper)? This decides how the baseline looks under dropouts.
3. Next-phase order: calibration + timeline scheduler (needed by every comparison), then
   the data-heterogeneity methods (FedProx/SCAFFOLD/FedNova), which are the easiest to add to this engine?
4. Should communication time be split per task (download / train / upload) in the logs?
   On the lossy link, ~55 % of a round was communication.
5. Git author is still the placeholder `fl6g team <fl6g@localhost>`. Use your GitHub identity from now on?
