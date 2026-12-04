# fl6g: agent instructions

Final-year BTech capstone: **"Federated Learning and Edge Computing in 6G"**.
This file is the single source of rules for AI agents working in this repo.
`AGENTS.md` is a byte-for-byte **copy** of this file (no symlinks on NTFS). Edit
`CLAUDE.md`, then copy it over `AGENTS.md`. Rules from the old "Capstone" folder or its
AGENTS.md do not apply.

## Hosts: dev machine ≠ target machine

**The final experiments and demo run on a different PC from the one we develop on.** Its
specs are not known yet. Everything must be **host-agnostic**:

- **Never hard-code** CPU numbers, core counts, cpusets, memory sizes or absolute timings.
  Get them from `scripts/host_profile.py` (topology, SMT siblings, hybrid P/E cores, RAM,
  cpufreq, Docker mode) and from per-host calibration.
- Heterogeneity is specified as **relative client speeds** (e.g. 1 : 0.75 : 0.5 : 0.25),
  not as fixed `--cpus` values. Quotas are calibrated on the host that runs the
  experiment, and that host's calibration is saved with every run.
- Numbers measured on the dev laptop are for development only. **Only results from the
  target machine go into the report.** Anything a run result depends on (host profile,
  calibration, power profile, CPU frequency) is recorded per run.
- New target machine: follow `docs/TARGET_HOST.md`, then `bash scripts/phase0_all.sh`.
  All required checks must pass before running experiments there.
- Target requirements: Linux with native **Docker Engine** (not Docker Desktop), cgroup v2,
  `sch_netem`/`sch_tbf` available, x86-64 or arm64. Minimum sizing is in `docs/TARGET_HOST.md`.

**Dev laptop** (development only): Linux Mint 22.3 (noble), i5-8300H 4C/8T, 8 GB RAM with
often less than 2 GB free, so be careful with memory there. The CPU runs in the power-saver
profile, so dev benchmarks are not representative.

**Working rules on any host:**
- The repo may live on NTFS (it does on the dev laptop: `/media/ved/Data/fl6g`).
  `core.fileMode false`; don't rely on chmod, +x or symlinks. Run scripts as
  `bash x.sh` / `python3 x.py`, never `./x`.
- Docker: rootful Docker Engine from Docker's official apt repo, with data-root at the
  default `/var/lib/docker`. Never put it on NTFS.
- Everything the experiments run lives in pinned Docker images, so the target machine
  only needs Docker, Python 3 and git.
- Never change host network interfaces outside containers, and make no permanent host
  config changes beyond installing Docker. The user runs sudo commands; agents print them
  and wait, and never type passwords.

## Project scope (fixed)

- **Main paper:** Duan et al., "Combining Federated Learning and Edge Computing Toward
  Ubiquitous Intelligence in 6G Network", IEEE Communications Surveys & Tutorials, 2023.
- We address three of its challenges, using **only methods cited in that paper** (no new
  methods). Each method is implemented from its **original paper**, not the survey's summary.

| Challenge (survey section) | Required | Optional |
|---|---|---|
| System dynamicity / network instability (Sec. III-E) | SAFA [68], adaptive deadline ADD [118] | top-k sparsification / quantization (Sec. V-A) |
| System heterogeneity (Sec. III-B) | FedAsync [62], FedBuff [64] | FedAT [67] |
| Data heterogeneity (Sec. III-C) | FedProx [42], SCAFFOLD [44] | FedNova [47] |
| Baseline | FedAvg | |

## Testbed (emulates 4 Raspberry Pis)

- 1 server + 4 client Docker containers on one laptop, talking over **real TCP** on a
  user-defined bridge network.
- System heterogeneity: per-container `--cpus`, `--cpuset-cpus` and `--memory`
  (`--memory-swap` always equal to `--memory`). Values come from the host profile and
  calibration, never from constants in code.
- One PyTorch thread per client (`torch.set_num_threads(1)`), each client pinned to its own
  physical core when the host has enough cores.
- Network: `tc netem` (delay/jitter/loss) and `tc tbf` (bandwidth) *inside* containers
  (`--cap-add NET_ADMIN`), so the host's interfaces are never touched.
- Dynamics: `emu/timeline.py` changes link conditions over time (explicit events, CSV
  traces, seeded Gilbert-Elliott) and causes outages: sleep (`docker pause`), blackhole
  (100 % loss both ways), crash (`docker kill` + `start`). Timelines are expanded to an
  explicit event list before the run and saved; every event's planned vs applied time and
  `tc` readback are logged.
- Scenarios: one run = network preset (stable/moderate/harsh) + system preset
  (homogeneous/mild/severe = slowdowns 1:1:1:1, 1:1:2:4, 1:2:4:8) + data preset (alpha) +
  method + seed (`emu/presets.py`).

## FL engine

- Our own lightweight engine: Python `asyncio` + PyTorch CPU, length-prefixed TCP messages.
  **Not Flower.**
- One event-driven server. A strategy object decides *when* to aggregate and *how* to
  weight updates, so synchronous (FedAvg/FedProx/SCAFFOLD/FedNova/ADD), asynchronous
  (FedAsync), and semi-asynchronous (SAFA/FedBuff/FedAT) methods share one engine.
- Implemented (`fl/strategies/`): `fedavg` (3x-healthy-round safety timeout + min_clients),
  `fedavg_wait` (no timeout: the straggler-cost baseline), `fedprox`, `scaffold`, `fednova`,
  `fedasync`, `fedbuff`, `fedat` (async: `fl/strategies/asyncbase.py`; eval every >= 10 s of
  wall clock by default, staleness stats in every summary), `safa`, `add` (dynamicity;
  T_lim / theta_T / epsilon resolved from the calibration by the orchestrator; ADD's idle
  unselected clients report state every round by timed probes, bytes counted separately).
  Each docstring has the paper's equations and every engine-specific choice.
- A cancelled task's re-sent update (client reconnected) is judged by the strategy
  (`judge_resend`): sync rejects it, async/SAFA accept it under their staleness rules.
  Sync rounds preempt a client's expired/cancelled task when re-tasking it (`preempt_task`).
- Budgets of the final runs are host-agnostic: `server.budget_rounds` x the predicted healthy
  round of `server.budget_ref` on this host's calibration (`emu/runlength.budget`).
- Method state that travels with the model (SCAFFOLD controls) uses extra tensors in the
  same frames and is counted separately in traffic stats.
- Dataset/model to start: Fashion-MNIST + small CNN. Dirichlet label partitioning with
  alpha ∈ {100, 0.5, 0.1}.

## Experimental rules (carry forward)

1. The server **rejects stale, duplicate and late updates** according to the strategy's
   rules, and logs every rejection with a reason.
2. Outage/link schedules are **fixed in wall-clock time** and **identical across compared
   arms**.
3. **Verify, don't trust config:** read back actual cgroup limits (`cpu.max`,
   `memory.max`, `cpuset.cpus.effective`) and measure netem/tbf with `ping`/`iperf3`
   before each experiment batch.
4. **FedProx with mu=0 must equal FedAvg exactly** (same seed → identical weights). Keep
   this as a test.
5. Plot accuracy against **wall-clock time**, not just rounds.
6. **Paired seeds** across compared arms (same partition, init and schedule).
7. Every run saves its full resolved config + `git rev-parse HEAD` (+ dirty flag) into its
   results directory, **plus the host profile and calibration it ran with**.
8. Compared arms run on the **same host**, with the same power profile and the same calibration.
9. Non-smoke runs need a matching `calibration/<fingerprint>.json` (`python3 -m emu.calibrate`);
   runs without one must say `smoke = true` and are labelled SMOKE.
10. Tuning runs evaluate on the validation split (`eval_set = "val"`, 5,000 train images held
    out with a fixed `split_seed`); reported runs use `eval_set = "test"`.
11. Run labels: SMOKE (uncalibrated), CHECK (integration check), TUNING (hyperparameter
    selection on val), DEV (dev-laptop comparison, not for the report). Only unlabelled
    ("calibrated") runs from the target host go into the report.
12. Tuned hyperparameters are frozen in `configs/frozen.toml` with their selection table
    (`python3 -m emu.freeze`); later comparisons read them from there, never re-tune silently.
13. CPU quotas stay fixed from calibration during a run (no online correction). The in-run
    achieved slowdown per client is recorded in every summary as a measured covariate.
14. Comparisons use a fixed wall-clock budget per comparison and report the
    accuracy-vs-wall-clock area / budget, final accuracy, time to target (censored if never
    reached), accepted updates per client and bytes up/down including method extras
    (`fl/metrics.py`).
15. Host interference QC (`emu/hostload.py`, `emu/batch.py`): every run records CPU used by
    non-container host processes (`manifest.host_interference`). A batch marks a run
    `invalid` and reruns it when the mean exceeds `max_host_cpu` (default 1.0 core), and
    flags a done run `host-disturbed` in the ledger `qc` column when > `qc_slow_pct`
    (default 10 %) of its rounds exceed 1.07x its p25 round time (dynamic runs: compute
    per step > 1.25x the client's p25). Final batches (`qc_rerun_once = true`): a flagged
    run is rerun **once**; flagged again, it is kept and reported. Never loop. Keep the
    host idle (no browser video) during batches.

## Workflow (from the planner)

- At the end of every phase: append a dated section to `PROGRESS.md` (goal, what was
  built, exact commands, measured numbers, what failed or was skipped, deviations, open
  questions for the planner). Commit small result summaries, push, and report
  "Phase N pushed" with the commit hash.
- **Do not start the next phase until the user pastes its prompt.**
- Tests: `docker run --rm -v "$PWD:/app" -w /app fl6g-torch:p1 python -m unittest discover -s tests -t .`
- Calibration (once per host / power profile / image): `python3 -m emu.calibrate`.
- Experiments: `python3 -m emu.orchestrator configs/<file>.toml`; batches of
  (config, seed) cells: `python3 -m emu.batch configs/batches/<name>.toml` (one run at a
  time, seeded random order, resumable, ledger in `results/batches/<name>/`). Never
  `docker run` FL containers by hand for results.

## Repo conventions

- `data/`, `*.pt` and virtualenvs are git-ignored. In `results/`, only small summaries
  are tracked (summary/manifest/config/host_profile/partition JSON, eval.csv, plot.png,
  report.md, timeline.json/timeline_applied.jsonl, top-level `phase0_*.json`; see
  `.gitignore`). `calibration/*.json` is tracked. Raw events, logs and datasets stay local.
  Keep committed files under ~1 MB.
- GitHub: private team repo `aad1tyaaaaa/Federated-Learning`
  (https://github.com/aad1tyaaaaa/Federated-Learning), branch `main`.
- `research/` holds the literature matrix, paper PDFs and host inventories (read-only reference).
- `archive/old-capstone.zip` is a frozen backup of the previous workspace. Don't edit it.
- Commit after each completed step. Repo-local git author: Vedang Rode
  (`79353748+HolyPerfume@users.noreply.github.com`); never change global git config.
