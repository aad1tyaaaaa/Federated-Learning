# Architecture (draft)

Status: Phase 1 implemented the engine (§2), FedAvg, links and the orchestrator (§3).
Phase 2 added heartbeats and update re-sending, per-task timing, CPU calibration (§3.1),
the timeline scheduler (§3.2), scenario presets (§3.3) and the run-length model (§3.4).
The rules in `CLAUDE.md` don't change.

## 1. Overview

```
 target host (any Linux PC, rootful Docker Engine, cgroup v2)
 ┌───────────────────────────────────────────────────────────────────────┐
 │  orchestrator (host python)                                           │
 │   ├─ host profile + calibration → cpusets, quotas, memory limits      │
 │   ├─ launches containers with per-client --cpus/--cpuset/--memory     │
 │   ├─ link scheduler: docker exec <c>-net tc qdisc replace (timeline)  │
 │   ├─ dropout scheduler: docker pause/unpause/kill (timeline)          │
 │   └─ verifier: reads cgroup files, ping/iperf3 probes → run manifest  │
 │                                                                       │
 │   docker bridge network "fl-net" (user-defined)                       │
 │   ┌──────────┐   TCP    ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────┐ │
 │   │ server   │◀────────▶│ client-0 │ │ client-1 │ │ client-2 │ │ c-3│ │
 │   │ strategy │          │ netem/tbf│ │ netem/tbf│ │ netem/tbf│ │ ...│ │
 │   └──────────┘          └──────────┘ └──────────┘ └──────────┘ └────┘ │
 └───────────────────────────────────────────────────────────────────────┘
```

All shaping happens inside each **client** container: the uplink on `eth0` egress, and the
downlink on `ifb0`, which receives `eth0` ingress through a u32 redirect (`emu/links.py`).
Host interfaces are never modified.

## 2. FL engine

### 2.1 Wire protocol
- TCP, one persistent connection per client. Frame = 4-byte big-endian length + payload.
- Payload = JSON header (with a `[name, dtype, shape]` list) + raw tensor bytes in
  `state_dict` order, so there's no pickle over the network (`fl/protocol.py`, max frame 512 MiB).
- Message types: `HELLO(cid, n_samples, pending_task)`, `TASK(task_id, version, round, k,
  seed, config, deadline, t_dispatch_unix, weights)`, `UPDATE(task_id, base_version,
  n_samples, n_steps, train_loss, timing, weights)`, `ACK/REJECT(task_id, reason)`,
  `HEARTBEAT`, `BYE`.
- Liveness: either end sends `HEARTBEAT` after `hb_interval_s` (2 s) without sending, and
  aborts the connection when no byte arrived for `hb_timeout_s` (20 s). Progress is
  tracked per 256 KiB chunk, so a slow transfer is not mistaken for a dead link. A paused
  or blackholed client is detected this way; a killed one by the TCP reset.
- Delivery: a client keeps its finished update until the server answers it (ACK or
  REJECT). If the connection dies first, it reconnects and re-sends; the server judges
  the late copy (normally `stale` or `late`). Tasks queued but not started on a dead
  connection are dropped (the server cancelled them).
- `extras` carries method-specific state: SCAFFOLD control-variate deltas, FedNova `tau`
  and normalisation factor, compressed-update indices for top-k.

### 2.2 Server
One asyncio event loop. Server state is `(global_weights, version, strategy_state)`.

```
on_client_connected  -> strategy.on_join(client)
on_update(u)         -> validate(u)  # reject: unknown task, duplicate task_id,
                                     #   base_version too stale for strategy,
                                     #   arrived after task deadline
                     -> strategy.on_update(u) -> maybe aggregate()
on_timer(t)          -> strategy.on_timer(t)  -> maybe aggregate() / dispatch()
aggregate()          -> new weights, version += 1, log eval point (wall-clock)
dispatch()           -> strategy.select(clients) -> send TASKs
```

Every accepted or rejected update is logged with wall-clock time, client, versions and
reason. Rejection reasons: `unknown_task`, `wrong_client`, `duplicate`, `late` (expired, or
cancelled while the model has not moved on), `stale` (cancelled and the model has moved
on), `version_mismatch`, `bad_shape`, `bad_dtype`, `non_finite`, plus strategy reasons.
Rejecting the sender's own outstanding task ends that task (`rejected`) and notifies the
strategy, so a synchronous round never waits for an update it has already discarded.

Seeds: the training seed of a client's k-th task is `sha256(run_seed:cid:k)`. For sync
FedAvg with C=1 and no dropouts k equals the round, which is what Phase 1 used.

Evaluation: every `eval_every_versions`-th version, at most once per
`eval_min_interval_s`; skipped versions are logged; the final model is always evaluated.
`eval_set` is `val` (5,000 images held out of the train set with a fixed `split_seed`,
for tuning) or `test` (reported runs). The partition uses `data_seed` (default: run seed).

Per-task timing (`summary.json` → `timing`): server dispatch, client receive-complete,
train start/end, upload start, server receive-complete, all as Unix time from the shared
host clock (CLOCK_REALTIME is not namespaced, so container clocks are the same clock).
Derived per client: download, queue, compute, upload, turnaround, idle wait (accepted →
next task); per round: round time and aggregation time.
Aggregation sums updates in **client-id order**, not arrival order. Floating-point addition
is not associative, and arrival order depends on timing, so this keeps seeded runs
bit-identical (tested in `tests/test_e2e.py`).

### 2.3 Strategy interface

The server is strategy-agnostic (`fl/strategies/base.py` documents the full API): a
strategy reacts to `on_hello / on_start / on_client_joined / on_client_left / on_update /
on_task_expired / on_task_cancelled`, may veto an update in `validate`, and drives the run
with `srv.dispatch(cid, cfg, round, deadline)`, `srv.commit(weights, info)`,
`srv.call_later` and `srv.stop`. `client_config` sends hyperparameters with each task
(lr, batch, K, FedProx mu, time budget, SCAFFOLD flag).

Method state that travels with the model (SCAFFOLD's c down, dc up, a resynced c_i) rides
in the same frames as extra tensors named `<tag>/<param>` (`task_payload`,
`upload_tags`); the server checks them like weights (shape, dtype, finite) and counts
their bytes separately (`summary.traffic.extra_*`).

| Method (`name`) | When to aggregate | Weighting / client side |
|---|---|---|
| FedAvg (`fedavg`) | sync round: all selected answered, expired (fixed 3x-healthy timeout) or cancelled; ≥ min_clients | n_k weighted (or `weighting = "uniform"`) |
| FedAvg-wait (`fedavg_wait`) | as FedAvg, no timeout (waits; only leaves/cancels end a task) | n_k weighted |
| FedProx (`fedprox`) | as FedAvg | client adds mu (w − w_t) to each gradient; optional per-task time budget (`partial_work`); mu=0 ≡ FedAvg bit-for-bit (test) |
| SCAFFOLD (`scaffold`) | as FedAvg | option II controls; uniform average, eta_g; c_i committed on ACK, persisted, hash-checked, resynced; 2x bytes |
| FedNova (`fednova`) | as FedAvg | x − tau_eff Σ p_i (x − y_i)/tau_i (vanilla SGD); equal K ≡ FedAvg |
| ADD | sync round, deadline adapted per round | updates after deadline rejected |
| SAFA | semi-async: round ends when a quorum fraction arrives | lag-tolerant caching, staleness bound; stale clients forced to resync |
| FedAsync (`fedasync`) | async: every accepted update is a commit; each client re-tasked at once | x ← (1 − a_t) x + a_t x_new, a_t = a·s(t − tau) (constant / polynomial / hinge); client adds rho (w − x_tau) (FedProx path); optional max_staleness |
| FedBuff (`fedbuff`) | async: flush every K_buf accepted updates | buffer += (1/√(1+staleness))·(y − x_tau); x ← x + eta_g·buffer/K_buf; server keeps x_tau per task |
| FedAT (`fedat`) | profiling round → latency tiers; sync FedAvg inside a tier, tiers commit asynchronously | global = Σ_m (T_{M+1−m}/T)·w_tier_m (Eq. 5); client (lambda/2)‖w − w‖² (FedProx path); no compression |

Each implementation follows its original paper. The equations and every engine-specific
choice (what the paper leaves open or what our engine changes) are in the strategy's
docstring.

### 2.4 Client
- Long-lived process: connect → wait for `TASK` → local train (PyTorch CPU,
  `torch.set_num_threads` matched to the CPU quota) → send `UPDATE`.
- Holds only its Dirichlet shard (indices precomputed by the orchestrator from the seed).
- On reconnect after pause/kill, it re-sends `HELLO` and the server decides whether to resync it.

## 3. Emulation layer

| Concern | Mechanism | Verification (saved in run manifest) |
|---|---|---|
| CPU share | `--cpus`, `--cpuset-cpus` | `cat /sys/fs/cgroup/cpu.max`, `cpuset.cpus.effective` |
| Memory | `--memory` (+ `--memory-swap` = same) | `memory.max`, `memory.peak` |
| Delay/jitter/loss | `tc qdisc replace dev eth0 root netem ...` | `ping` RTT/loss to server |
| Bandwidth | tbf (child of netem, or root) | `iperf3` **UDP** at 2× rate (checks the limiter, ±15 %); TCP throughput recorded for information |
| Dropout | `docker pause`/`unpause` (sleep), 100 % loss both ways (blackhole), `docker kill` + `start` (crash) | server join/leave log, timeline log |

Links keep a fixed qdisc structure (root netem `1:` + optional tbf child `10:`) and change
with `tc qdisc replace`, so a change never passes through an unshaped state. netem gets a
per-(run seed, client, direction, event) PRNG seed, so paired arms draw the same loss
sequence.

### 3.1 Host abstraction and calibration (the target machine is not the dev laptop)

Experiment configs never contain raw hardware values. The resolution chain is:

```
config.toml [scenario]         host_profile.py              calibration/<fingerprint>.json
  network = "harsh"              topology, SMT siblings,      per slot: mean step time per
  system  = "severe"   ──▶       hybrid P/E cores, RAM,  ──▶  quota (sweep), solved quotas for
  alpha   = 0.1                  cpufreq/power profile,       1x/2x/4x/8x, verified per system
  (emu/presets.py)               Docker mode                  preset with all clients running
                                 → placement plan                      │
                                                                       ▼
                                                     resolved run config (saved per run):
                                                     cpuset, --cpus, --memory per container
```

- **Placement** (`emu/host_profile.py`): one logical CPU per client on separate physical
  cores. On hybrid CPUs, clients use one core type only. The server gets the CPUs off the
  clients' cores, or their SMT siblings if there's no spare core. The orchestrator
  refuses to start with unacknowledged placement warnings.
- **Calibration** (`emu/calibrate.py`, Phase 2): one container per slot runs the training
  step continuously (`fl/bench.py`); the host sweeps `docker update --cpus` over candidate
  quotas with all slots busy and records the mean step time per window (not the median:
  CFS hands out CPU in 100 ms periods, so a throttled step's wall time is quantised to
  whole periods and the median jumps by a full period between nearby quotas; the mean is
  what K steps cost). The 1x profile
  is the slowest slot at quota 1.0 (the fastest speed every slot reaches); the quota for
  slowdown s is interpolated in log-log space. Each system preset is then verified with
  all clients at their quotas at once and corrected (local log-log slope) until every
  client is within ±5 % of its target slowdown, up to 4 rounds. The fingerprint hashes
  host identity, power settings, image, cpusets and workload; non-smoke runs refuse to
  start without a matching calibration.
- **Sizing by measurement:** the FedAvg safety timeout defaults to 3x the healthy round
  time predicted from the calibration (§3.4). ADD deadlines and SAFA lag thresholds will
  be expressed the same way, so they mean the same thing on any host.
- Phase 0 dev-laptop numbers (`docs/PHASE0_REPORT.md`) are used only as a reference.

### 3.2 Timeline scheduler (`emu/timeline.py`)

Times are seconds after the start signal. Sources: explicit events (`link`, `sleep`,
`blackhole`, `crash`), a CSV trace (`t_s,cid,dir,delay_ms,jitter_ms,loss_pct,rate_mbit`)
and seeded Gilbert-Elliott chains (good/bad state per client per step, overrides merged
onto the base link, `rate_factor` scales the rate). Before the run, all sources expand
into one explicit sorted list of primitive events with full link specs (`timeline.json`,
with a sha256), so paired runs replay identical events. Overlapping outages of one
client are rejected. During the run one thread per client applies its events on time:
each link change is one `docker exec` that applies and reads back `tc -j qdisc show` for
both devices. The exec goes to a per-client **tc sidecar** (`<client>-net`, started with
`--network container:<client>`, `NET_ADMIN`, 64 MB, pinned to the server's cores): it
shares the client's network namespace but not its CPU quota, so a 0.13-core client does
not delay its own link changes (it did by up to 3.8 s before the sidecar). Link changes
for a paused or killed container are deferred until it runs again; after a crash, the
restarted client gets a fresh netns, so its sidecar is restarted too and the ifb redirect
and current link are applied first. Every event is
logged with planned time, applied start/end, lag, result and readback
(`timeline_applied.jsonl`). Stated tolerance: the command has finished within 1 s of the planned time (2 s for a
container `start`, which alone takes ~1 s).

### 3.3 Scenario presets (`emu/presets.py`)

One run = network preset + system preset + data preset + method + seed.

| Axis | Presets |
|---|---|
| network | `stable`: base links (one-way 5/10/20/40 ms, 100/50/20/10 Mbit/s); `moderate`: + jitter 25 % of delay + 1 % loss; `harsh`: + Gilbert-Elliott swings (10 s steps, good 1 % loss, bad rate x0.2 + 5 % loss, ~37.5 % bad, ~2.5 % mean loss) + c1 sleep 30 s @150 s, c2 blackhole 40 s @270 s, c3 sleep 30 s @420 s |
| system | `homogeneous` 1:1:1:1, `mild` 1:1:2:4, `severe` 1:2:4:8 (target slowdowns) |
| data | Dirichlet alpha 100 / 0.5 / 0.1 |

### 3.4 Run-length model (`emu/runlength.py`)

Synchronous round: `T_round = max_k [D_k + K·s_k·t_1 + U_k + o] + a`, with
`D_k, U_k = B / R_k + h_k·RTT_k` (B model bytes, R effective TCP goodput = min(0.95·rate,
Mathis bound under loss), h_k slow-start round trips after idle), t_1 the calibrated 1x
step time, s_k the slowdown, o a per-task overhead and a the aggregation time. A 40-round
run takes ≈ 40·T_round. See PROGRESS.md (Phase 2, 2g) for numbers and sizing options.

## 4. Experiment protocol
- Run = (strategy, config, seed, partition alpha, timeline). Paired seeds across arms.
- Output `results/<run_id>/`: `config.toml` (as given), `server_config.json` (resolved),
  `host_profile.json`, `calibration.json`, `manifest.json` (git commit + dirty flag,
  label SMOKE/calibrated, resolved quotas, verified limits, probes, timeline result,
  peak memory), `timeline.json` (planned) + `timeline_applied.jsonl`, `events.jsonl`,
  `eval.csv` (version, t_commit_s, accuracy, loss), `summary.json`, `plot.png`, `report.md`.
- Plots: accuracy vs wall-clock (primary), accuracy vs rounds/versions (secondary),
  bytes sent, rejected-update counts.
- Metrics (`fl/metrics.py`, in every `summary.json`): accuracy-vs-wall-clock area / fixed
  budget, final accuracy, time to target accuracy (censored if never reached), accepted
  updates per client, bytes up/down incl. method extras, in-run achieved slowdown per client
  (a measured covariate; quotas stay fixed from calibration).
- Batches (`emu/batch.py`): (config, seed) cells with dotted overrides, run one at a time in
  a seeded random order; resumable; `results/batches/<name>/ledger.csv` keeps every attempt
  (failed ones too), `report.md` + plots per group. Labels: SMOKE, CHECK, TUNING, DEV.
  Host QC: `emu/hostload.py` samples /proc for CPU used outside the containers during each
  run; mean > `max_host_cpu` → attempt `invalid` and the cell is rerun (up to
  `max_attempts`); > `qc_slow_pct` % of rounds above 1.07x the run's p25 round →
  `qc = host-disturbed` (kept, flagged). `--invalidate CELL=REASON` marks a done attempt by hand.
- Tuned values are frozen in `configs/frozen.toml` (`emu/freeze.py`) with the selection table.

## 5. Repo layout

```
fl6g/
  CLAUDE.md  AGENTS.md  README.md  .gitignore
  docs/            ARCHITECTURE.md  PHASE0_REPORT.md  methods/
  research/        LITERATURE_MATRIX.csv  host-inventory/  papers/
  archive/         old-capstone.zip
  docker/          Dockerfile (python + torch-cpu + iproute2 + iperf3)
  fl/              engine: protocol.py server.py client.py strategies/ data.py models.py train.py metrics.py
  emu/             orchestrator.py batch.py freeze.py timeline.py presets.py calibrate.py runlength.py links.py report.py
  calibration/     <fingerprint>.json per host/power profile/image
  configs/         experiment TOML files
  scripts/         phase0 checks, benchmarks
  tests/           protocol, strategies (FedProx mu=0 == FedAvg), timeline determinism
  results/ data/   git-ignored
```
