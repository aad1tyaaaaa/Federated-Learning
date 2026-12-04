# Final experiment plan (Phase 6, target PC)

Everything here runs on the **target PC**, never on the dev laptop (CLAUDE.md "Hosts"). Only
these unlabelled ("calibrated") runs, evaluated on the **test** split, go into the report.
Phase 5 prepared the batches; nothing in this file has been run yet.

## 1. Matrix

All runs: 4 clients (emulated Raspberry Pis), Fashion-MNIST + McMahan CNN, lr 0.05, batch 32,
5,000 training images held out (same training data as the tuning runs), evaluation every
≥ 10 s of wall clock on the 10,000 test images, target accuracy 0.70 for time/MB-to-target,
**seeds 0, 1, 2** with paired seeds (same partition, initial model, per-client batch order
and link/outage schedule for every arm of a seed). Frozen hyperparameters are read from
`configs/frozen.toml` (`@frozen:` in the batch files), re-frozen on the target first (§3).

| block | batch file | scenario | K | methods | runs |
|---|---|---|---|---|---|
| Data heterogeneity | `final_data.toml` | stable / homogeneous, α ∈ {100, 0.5, 0.1} | 100 | fedavg, fedprox, scaffold, fednova | 4 × 3 × 3 = 36 |
| System heterogeneity | `final_system.toml` | stable, α 0.5, system ∈ {homogeneous, mild, severe} | 25 | fedavg, fedavg_wait, fedasync, fedbuff, fedat | 5 × 3 × 3 = 45 |
| Dynamicity | `final_dynamicity.toml` | mild, α 0.5, network ∈ {stable, moderate, harsh} | 25 | fedavg, fedavg_wait, safa, add, fedbuff | 5 × 3 × 3 = 45, of which 9 reused (below) → 36 |
| Combined | `final_combined.toml` | harsh / severe / α 0.1 | 25 | fedavg, fedprox, scaffold, fedasync, fedbuff, safa, add | 7 × 3 = 21 |

- **Reuse:** the stable arms of fedavg, fedavg_wait and fedbuff in the dynamicity block are the
  system block's mild cells (identical scenario, K, budget rule and seeds), so they are run
  once (`final_system`) and read from there in the analysis.
- **FedAT** only in the system block, literal (planner, Phase 5). **α 0.1 with async methods**
  in the combined block shows the fast-client data bias (planner).
- **ADD with state reporting** (planner, Phase 5.5): at every round start each idle,
  unselected client runs a timed probe (an empty exchange, then 256 KiB down + 256 KiB up),
  scaled to the model size, plus K × its last measured step time (or the calibration
  prior); this keeps T_i current for all clients, as the paper's per-round reports do.
  Probe bytes are counted separately (`probe MB` column; included in MB-to-target).
- **FedProx in the combined block** uses the μ frozen at K = 100 on the data block's scenario
  (the only tuned μ). The combined block has K = 25; this is a caveat for the report, not a
  re-tuning.

### Budgets (host-agnostic)

A fixed number of seconds does not transfer between hosts, so every block sets
`server.budget_rounds = N` with a block-wide reference scenario (`server.budget_ref`): the
orchestrator sets `max_wall_s = time_budget_s = N ×` the predicted healthy FedAvg round of
the reference on **this host's calibration** (`emu/runlength.budget`), rounded up to 10 s,
and at least `server.budget_min_s`. Every arm of a block gets the same budget; the manifest
records it (`manifest.budget`).

| block | N rounds | reference | min | dev-laptop budget |
|---|---|---|---|---|
| data | 40 | homogeneous / stable / K 100 | – | 800 s |
| system | 30 | mild / stable / K 25 | 480 s | 610 s |
| dynamicity | 30 | mild / stable / K 25 | 480 s (harsh outages at 150/270/420 s must fall inside) | 610 s |
| combined | 30 | severe / stable / K 25 | 480 s | 800 s |

Metrics per run (`fl/metrics.py`, `summary.json`): accuracy-vs-wall-clock area / budget,
final and best accuracy, time-to-target and MB-to-target (both censored), accepted updates
per client, staleness, bytes down/up incl. method extras, achieved slowdown per client; per
batch: accuracy-vs-time and accuracy-vs-MB plots per group, QC flags, outage recovery and
tasks lost to outages (`emu/outages.py`).

## 2. Machine time

`python3 -m emu.plan configs/batches/final_*.toml` (budgets from the newest calibration plus
a per-run overhead of 100 s: container start, link set-up and verification, collection,
plots; measured mean 98 s on the dev laptop). With the **dev-laptop calibration**
(`1394ca20b6ab`, power-saver profile, t_ref 89.5 ms):

| batch | runs | budget per run (s) | machine time (h) |
|---|---|---|---|
| final_tuning_data | 6 | 800 | 1.5 |
| final_tuning_async | 5 | 610 | 1.0 |
| final_tuning_dyn | 12 | 610 | 2.4 |
| final_data | 36 | 800 | 9.0 |
| final_system | 45 | 610 | 8.9 |
| final_dynamicity | 36 | 610 | 7.1 |
| final_combined | 21 | 800 | 5.2 |
| **total** | **161** | | **35.1** |

Add the QC reruns: every final batch has `qc_rerun_once = true`, so a run flagged
`host-disturbed` is rerun **once** and, if flagged again, kept and reported (never more; §4
step 9). Expect ~5-10 % extra on a target with > 4 physical cores; on the 4-core dev laptop
6 of 10 dynamic DEV runs were flagged (c0 placement), which would add ~35 %. On the target,
re-run `emu.plan` right after calibration: the budgets scale with its calibrated step time
t1 (compute dominates the reference round: ~K t1 s_max), the link part (≈ 2 × 6.65 MB over
the slowest preset link, ~5-6 s at 10 Mbit/s) does not, and the dynamicity/combined blocks
never go below 480 s. A host 2× faster per step than the laptop's power-saver setting
brings the total to roughly 22-24 h (budgets about halve, except the 480 s floors, and the
overhead stays).

### Decision rule (planner, Phase 5.5)

- **The target PC is available for 2 continuous days (≥ 48 h): no cuts.** Run everything
  as specified (3 seeds everywhere).
- **Otherwise: apply cuts A-D** (below), keeping 3 seeds for every main comparison. **Never
  cut E** (2 seeds everywhere). Record which cuts were applied in PROGRESS.md and in the
  batch files' comments.

### Cuts A-D, in order

| cut | saves (laptop numbers) | trade-off |
|---|---|---|
| A. data block budget 40 → 30 rounds | 36 × 200 s ≈ 2.0 h | K = 100 rounds are long; fewer rounds means less converged final accuracy (the area metric and time-to-target stay valid). |
| B. fedavg_wait on stable links: seed 0 only (system block, 3 presets) | 6 runs ≈ 1.2 h | Phase 4 found FedAvg ≡ fedavg_wait on stable links (the timeout never fires); one seed still shows it, but no seed variance for that arm. |
| C. FedAT: seed 0 only | 6 runs ≈ 1.2 h | FedAT is optional and behaves deterministically-bad with 4 clients / 2 tiers (Eq. 5 mirroring, start-up stall); no error bars for it. |
| D. homogeneous system preset: 2 seeds | 5 runs ≈ 1.0 h | the sanity preset of the system block gets weaker error bars. |
| E. all blocks: 2 seeds (0, 1) | 52 runs ≈ 11 h | halves the confidence of every comparison; only if the target is much slower than expected. |

A + B + C + D bring the laptop-speed estimate from 35.1 h to ~29.7 h. Cut E is listed only
for completeness; the planner ruled it out. Never cut the tuning batches or the
combined block's seeds: the first decides every frozen value, the second is the headline
"all three challenges at once" result.

## 3. Target-host tuning (first, eval on val)

Same rules as Phases 3-5 (max validation accuracy-time area over the budget; ties within
0.002 go to the default), now with the target's calibration:

| batch | scenario | grid | default on tie | freeze block |
|---|---|---|---|---|
| `final_tuning_data` | stable / homogeneous / α 0.1, **K = 100** | FedProx μ ∈ {0.001, 0.01, 0.1, 1}; SCAFFOLD divergence check; FedAvg ref | smaller μ | `[fedprox]`, `[scaffold]` |
| `final_tuning_async` | stable / severe / α 0.5, K 25 | FedAsync a ∈ {0.6, 0.9}; FedBuff η_g ∈ {1.0, 0.5}; FedAvg ref | a 0.6, η_g 1.0 | async block |
| `final_tuning_dyn` | harsh / mild / α 0.5, K 25 | SAFA τ ∈ {2, 3, 5}; ADD θ_rel ∈ {0.4, 1.5, 3.0, 6.0} × ε_rel ∈ {0.5, 1.0} (with state reporting); FedAvg ref | τ 5, (θ_rel 0.4, ε_rel 0.5) | dynamicity block |

Selection is the validation accuracy-time area for **every** method (decided in advance,
planner Phase 5.5); the freeze tables also list the final validation accuracy and, for ADD,
the accepted updates per client and the number of clients covered (`clients_covered`),
which go into the report next to the chosen value (ADD can trade coverage for round time).

The dev-laptop values frozen in Phases 3-5 are only defaults; the target re-freezes all of
them (`python3 -m emu.freeze results/batches/final_tuning_<x>` after each batch; each
freeze replaces only its own block of `configs/frozen.toml`).

## 4. Runbook on the target PC

1. **Setup.** Follow `docs/TARGET_HOST.md` §1-2 (Docker Engine, git, python3; the person at
   the machine runs the sudo commands). `git clone` the repo, then
   `docker build -t fl6g-torch:p1 -f docker/torch-cpu.Dockerfile docker`.
2. **Phase 0 checks.** `bash scripts/phase0_all.sh`; every required check must pass
   (exit 0). Commit `results/phase0_<hostname>.json`. Check that the placement gives the
   server its own physical cores (`clients_sharing_server_core` empty in a manifest).
3. **Fix the CPU frequency behaviour** for the whole campaign (TARGET_HOST.md §3.2: AC power,
   `powerprofilesctl set performance` or the governor), same turbo state throughout.
4. **Calibration.** `python3 -m emu.calibrate` (~10 min) → `calibration/<fp>.json`; all three
   system presets `ok`; commit it. Re-calibrate (and restart the campaign) if the power
   profile, image or host changes.
5. **Tests.** `docker run --rm -v "$PWD:/app" -w /app fl6g-torch:p1 python -m unittest discover -s tests -t .`
6. **Estimate and cuts.** `python3 -m emu.plan configs/batches/final_*.toml` (+ ~5-10 % for
   QC reruns). If the PC is available for **≥ 48 continuous hours**, run everything (no
   cuts). Otherwise apply **cuts A-D** of §2, never E (A: `budget_rounds` 40 → 30 in
   `final_data.toml`; B/C/D: `seeds` of the named cells), commit, note in PROGRESS.md.
7. **Tuning** (keep the host idle: no browser, no IDE indexing):
   ```
   sg docker -c 'python3 -m emu.batch configs/batches/final_tuning_data.toml'
   python3 -m emu.freeze results/batches/final_tuning_data
   sg docker -c 'python3 -m emu.batch configs/batches/final_tuning_async.toml'
   python3 -m emu.freeze results/batches/final_tuning_async
   sg docker -c 'python3 -m emu.batch configs/batches/final_tuning_dyn.toml'
   python3 -m emu.freeze results/batches/final_tuning_dyn
   ```
   Review `configs/frozen.toml` (the selection tables) and commit it **before** any block.
8. **Blocks** (any order; each is resumable, reruns host-disturbed runs, ledger and report in
   `results/batches/<name>/`):
   ```
   sg docker -c 'python3 -m emu.batch configs/batches/final_data.toml'
   sg docker -c 'python3 -m emu.batch configs/batches/final_system.toml'
   sg docker -c 'python3 -m emu.batch configs/batches/final_dynamicity.toml'
   sg docker -c 'python3 -m emu.batch configs/batches/final_combined.toml'
   ```
   Add `--accept-warnings` only for warnings that were reviewed (e.g. the placement warning
   on a 4-core host). Commit the ledgers/reports/summaries after each block (small files only,
   see `.gitignore`).
9. **QC.** Automatic (planner, Phase 5.5): a run flagged `host-disturbed` (slow rounds,
   or slow compute per step for dynamic runs) is marked `qc_flagged` and its cell rerun
   **once**; if the rerun is flagged again it is kept, its `qc` column says "(kept: flagged
   again after one rerun)", and the report must list it. Never rerun by hand beyond that.
   Runs with host interference > 1 core are `invalid` and rerun (at most `max_attempts` = 3
   attempts in all). In each `report.md`: every run `ok` or kept-after-rerun; `host_cpu_other` < 1 core; the
   calibration and power profile identical across all runs of a block (manifests); the
   achieved slowdowns recorded as a covariate.
10. **Analysis.** Per block and scenario: mean ± sd over seeds of area, final test accuracy,
   time-to-target and MB-to-target (censored counts reported separately), paired differences
   vs FedAvg per seed; accuracy-vs-time and accuracy-vs-MB plots (`report.md`); outage
   recovery and tasks lost per client for the dynamicity and combined blocks
   (`python3 -m emu.outages results/<run_id> ...`, also in each batch report).
