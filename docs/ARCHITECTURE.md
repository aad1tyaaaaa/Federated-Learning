# Architecture (draft)

Status: Phase 1 implemented the engine (§2), FedAvg, links and the orchestrator (§3).
Calibration (§3.1) and the timeline scheduler are still design-only. The rules in
`CLAUDE.md` don't change.

## 1. Overview

```
 target host (any Linux PC, rootful Docker Engine, cgroup v2)
 ┌───────────────────────────────────────────────────────────────────────┐
 │  orchestrator (host python)                                           │
 │   ├─ host profile + calibration → cpusets, quotas, memory limits      │
 │   ├─ launches containers with per-client --cpus/--cpuset/--memory     │
 │   ├─ link scheduler: docker exec <c> tc qdisc replace ... (timeline)  │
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
- Message types: `HELLO(client_id, capabilities)`, `TASK(task_id, model_version, weights,
  hyperparams, deadline)`, `UPDATE(task_id, base_version, delta|weights, n_samples,
  n_steps, extras)`, `ACK/REJECT(reason)`, `HEARTBEAT`, `BYE`.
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

Every accepted or rejected update is logged with wall-clock time, client, versions and reason.
Aggregation sums updates in **client-id order**, not arrival order. Floating-point addition
is not associative, and arrival order depends on timing, so this keeps seeded runs
bit-identical (tested in `tests/test_e2e.py`).

### 2.3 Strategy interface

```python
class Strategy(Protocol):
    def on_start(self, ctx) -> list[Action]: ...
    def on_join(self, ctx, client) -> list[Action]: ...
    def on_update(self, ctx, update) -> list[Action]: ...   # Accept/Reject/Aggregate/Dispatch
    def on_timer(self, ctx, now) -> list[Action]: ...
    def aggregate(self, ctx, updates) -> Weights: ...
    def client_config(self, ctx, client) -> dict: ...         # e.g. FedProx mu, local steps
```

| Method | When to aggregate | Weighting / client side |
|---|---|---|
| FedAvg | all selected clients returned (sync round) | n_k weighted |
| FedProx | as FedAvg | client adds (mu/2)‖w − w_t‖²; mu=0 ≡ FedAvg (test) |
| SCAFFOLD | as FedAvg | client/server control variates in `extras` |
| FedNova | as FedAvg | normalised by local steps tau_k |
| ADD | sync round, deadline adapted per round | updates after deadline rejected |
| SAFA | semi-async: round ends when a quorum fraction arrives | lag-tolerant caching, staleness bound; stale clients forced to resync |
| FedAsync | on every update | alpha·s(staleness) mixing |
| FedBuff | every K buffered updates | staleness-weighted buffer average |
| FedAT | tiered: sync within tier, async across tiers | tier weighting |

Each implementation follows its original paper. Where the paper underspecifies something,
we document the choice in `docs/methods/<method>.md`.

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
| Dropout | `docker pause`/`unpause`/`kill` + restart | server join/leave log |

**Timeline file** (YAML): a list of `(t_seconds, target, action, params)` entries, fixed in
wall-clock time from run start. The same file is used for every arm in a comparison.

### 3.1 Host abstraction and calibration (the target machine is not the dev laptop)

Experiment configs never contain raw hardware values. The resolution chain is:

```
experiment.yaml                host_profile.py              calibration_<host>.json
  clients:                       topology, SMT siblings,      per client: --cpus that gives
    - speed: 1.0                 hybrid P/E cores, RAM,       the requested relative speed,
    - speed: 0.75       ──▶      cpufreq/power profile,  ──▶  measured with all clients running
    - speed: 0.5                 Docker mode                  (Phase 1: scripts/calibrate.py)
    - speed: 0.25                → placement plan
  memory_mb: 768                                                       │
  timeline: links.yaml                                                 ▼
                                                     resolved run config (saved per run):
                                                     cpuset, --cpus, --memory per container
```

- **Placement** (`scripts/host_profile.py --placement`): one logical CPU per client on
  separate physical cores. On hybrid CPUs, clients use one core type only. The server
  gets the CPUs off the clients' cores, or their SMT siblings if there's no spare core.
  The plan includes warnings (e.g. too few cores), and the orchestrator refuses to start
  an experiment with unacknowledged warnings.
- **Calibration** (Phase 1): starting from `--cpus = speed × ref`, run all clients at once
  on the benchmark workload, measure samples/s, adjust quotas (a few iterations) until
  the measured ratios are within ±5 % of the requested speeds. Store the result with the
  host profile hash, power profile and image digest. A run refuses to start if any of
  those differ from the calibration.
- **Sizing by measurement:** round deadlines (ADD), SAFA lag thresholds and link
  schedules are expressed relative to the calibrated per-step time and the measured
  per-update transfer time, so they mean the same thing on any host.
- Phase 0 dev-laptop numbers (`docs/PHASE0_REPORT.md`) are used only as a reference.

## 4. Experiment protocol
- Run = (strategy, config, seed, partition alpha, timeline). Paired seeds across arms.
- Output `results/<run_id>/`: `config.yaml` (fully resolved, including cpusets/quotas),
  `host_profile.json`, `calibration.json`, `git.txt` (commit + dirty),
  `manifest.json` (verified limits, probes), `events.jsonl`, `eval.csv` (wall_clock_s,
  version, accuracy, loss).
- Plots: accuracy vs wall-clock (primary), accuracy vs rounds/versions (secondary),
  bytes sent, rejected-update counts.

## 5. Repo layout (planned)

```
fl6g/
  CLAUDE.md  AGENTS.md  README.md  .gitignore
  docs/            ARCHITECTURE.md  PHASE0_REPORT.md  methods/
  research/        LITERATURE_MATRIX.csv  host-inventory/  papers/
  archive/         old-capstone.zip
  docker/          Dockerfile (python + torch-cpu + iproute2 + iperf3)
  fl/              engine: protocol.py server.py client.py strategies/ data.py models.py
  emu/             orchestrator.py timeline.py verify.py placement.py calibrate.py
  configs/         experiment YAMLs + timelines
  scripts/         phase0 checks, benchmarks
  tests/           protocol, strategies (FedProx mu=0 == FedAvg), timeline determinism
  results/ data/   git-ignored
```
