"""FedAvg: McMahan, Moore, Ramage, Hampson, Agüera y Arcas, "Communication-Efficient
Learning of Deep Networks from Decentralized Data", AISTATS 2017, Algorithm 1.

Server, each round t:
    m = max(C * K, 1);  S_t = random set of m clients
    for k in S_t in parallel: w^k_{t+1} = ClientUpdate(k, w_t)   (local SGD, batch B, lr eta)
    w_{t+1} = sum_{k in S_t} (n_k / m_t) w^k_{t+1},   m_t = sum_{k in S_t} n_k

Local work (planner decision, Phase 2): a FIXED number of local SGD steps per round,
`local_steps` (default 50), so every client does equal work per round. The paper's
E-epochs mode is available with `local_epochs` (and no `local_steps`); it is tested.

Engine-specific choices (the paper assumes every selected client returns):
  * K is the set of clients connected when the round starts. A round starts only when at
    least `min_clients` clients are connected (otherwise it waits, logged as round_wait).
  * Safety timeout `round_timeout_s` (fixed per run; the orchestrator's default is 3x the
    healthy round time predicted from the host calibration; None/0 = wait forever, as in
    the paper). A task still outstanding at the timeout expires and its update is
    rejected as late. A selected client that disconnects has its task cancelled.
  * When every selected task has been answered, expired, cancelled or rejected, the round
    aggregates over the updates that arrived (normalized by their n_k) if at least
    `min_clients` (default 2; capped at the number selected) arrived. Otherwise the round
    is skipped: logged as round_skipped, the model is unchanged, and the round counts.
  * This timeout is a fixed safety net, NOT the adaptive deadline of ADD: it never changes
    during a run, so baseline and ADD stay distinguishable.
  * An update whose base version is not the current global version is rejected as stale
    (cannot happen in a correct synchronous run; kept as a guard).
  * `partial_work` (default false) + `work_budget_s`: every task carries a training time
    budget; the client stops early at the budget and reports n_steps (FedProx's variable
    local work; FedAvg's paper instead drops stragglers). Off for FedAvg baselines.
  * Preemption (Phase 5): a client whose previous task expired or was cancelled may still
    be training it (or have it queued). Its new task carries `preempt_task`, so the client
    drops that stale work and starts the new round's task at once, instead of queueing the
    new task behind work whose update would be rejected anyway (without this, one missed
    deadline makes every later task of that client late too). Never applies on stable links
    where nothing expires.
  * `weighting` = "samples" (default, the paper's n_k / m_t) or "uniform" (1/|received|,
    as SCAFFOLD's server averages; used to test SCAFFOLD against FedAvg).

FedAvgWait ("fedavg_wait", planner decision, Phase 3): the same algorithm with NO round
timeout. A round ends only when every selected task has been answered, cancelled
(the client left, e.g. heartbeat timeout during an outage) or rejected. This is the
paper's "wait for everyone" baseline that makes the straggler cost visible next to the
3x-timeout FedAvg.
"""
from __future__ import annotations

import math
import time
from collections import OrderedDict

import numpy as np

from .base import Strategy, Task, Update


def weighted_average(updates: list[tuple[float, "OrderedDict[str, np.ndarray]"]],
                     dtype=np.float32) -> "OrderedDict[str, np.ndarray]":
    """sum_k (n_k / sum n) * w_k, accumulated in float64, returned as `dtype` (float32;
    float64 keeps full precision for a further server step)."""
    total = float(sum(n for n, _ in updates))
    keys = list(updates[0][1].keys())
    out = OrderedDict()
    for k in keys:
        acc = np.zeros(updates[0][1][k].shape, dtype=np.float64)
        for n, w in updates:
            acc += (n / total) * w[k].astype(np.float64)
        out[k] = acc.astype(dtype)
    return out


class FedAvg(Strategy):
    name = "fedavg"
    preempt_stale = True   # see "Preemption" in the module docstring

    def __init__(self, params: dict):
        super().__init__(params)
        if "round_deadline_s" in params:
            raise ValueError("round_deadline_s was renamed to round_timeout_s (Phase 2)")
        self.rounds = int(params["rounds"])
        self.fraction = float(params.get("fraction", 1.0))
        t = params.get("round_timeout_s")
        self.round_timeout_s = float(t) if t else None
        self.min_clients = int(params.get("min_clients", 2))
        self.partial_work = bool(params.get("partial_work", False))
        self.work_budget_s = params.get("work_budget_s")
        if self.partial_work and not self.work_budget_s:
            raise ValueError("partial_work needs work_budget_s (seconds of training per task)")
        self.weighting = params.get("weighting", "samples")
        if self.weighting not in ("samples", "uniform"):
            raise ValueError("weighting must be 'samples' or 'uniform'")
        c = params.get("client", {})
        if "local_epochs" in c and "local_steps" not in c:
            self.local = {"local_epochs": int(c["local_epochs"])}
        else:
            self.local = {"local_steps": int(c.get("local_steps", 50))}
        self.round = 0
        self.pending: set[int] = set()
        self.n_selected = 0
        self.results: list[Update] = []
        self.round_started_at = 0.0
        self._waiting = False
        self.last_task: dict[int, Task] = {}

    def on_start(self, srv) -> None:
        self.start_round(srv)

    def select(self, srv) -> list[int]:
        pool = srv.connected()
        m = max(int(math.ceil(self.fraction * len(pool) - 1e-9)), 1)
        return sorted(int(c) for c in srv.rng.choice(pool, size=min(m, len(pool)), replace=False))

    def start_round(self, srv) -> None:
        if self.round >= self.rounds:
            srv.stop("rounds_done")
            return
        need = max(self.min_clients, 1)
        if len(srv.connected()) < need:
            if not self._waiting:
                srv.log("round_wait", round=self.round, connected=srv.connected(), need=need)
                self._waiting = True
            srv.call_later(0.5, lambda: self.start_round(srv))
            return
        self._waiting = False
        self.round_started_at = srv.now()
        self.results, self.pending = [], set()
        selected = self.select(srv)
        self.n_selected = len(selected)
        srv.log("round_start", round=self.round, selected=selected, version=srv.version,
                timeout_s=self.round_timeout_s)
        for cid in selected:
            prev = self.last_task.get(cid)
            pre = (prev.task_id if self.preempt_stale and prev is not None
                   and prev.state in ("expired", "cancelled") else None)
            task = srv.dispatch(cid, self.client_config(srv, cid), self.round, self.round_timeout_s,
                                preempt_task=pre)
            self.last_task[cid] = task
            self.pending.add(task.task_id)

    def validate(self, srv, upd: Update):
        if upd.task.base_version != srv.version:
            return "stale"
        return None

    def on_update(self, srv, upd: Update) -> None:
        self.results.append(upd)
        self.pending.discard(upd.task.task_id)
        self._maybe_finish(srv)

    def on_task_expired(self, srv, task: Task) -> None:
        if task.task_id in self.pending:
            self.pending.discard(task.task_id)
            self._maybe_finish(srv)

    on_task_cancelled = on_task_expired

    def aggregate(self, srv, updates: list[Update]):
        # Sum in client-id order, not arrival order: floating-point addition is not
        # associative, and arrival order depends on timing, so seeded runs would differ.
        ordered = sorted(updates, key=lambda u: u.cid)
        return weighted_average([(self.weight(u), u.tensors) for u in ordered])

    def weight(self, u: Update) -> float:
        return 1.0 if self.weighting == "uniform" else float(u.n_samples)

    def _maybe_finish(self, srv) -> None:
        if self.pending:
            return
        need = min(self.min_clients, self.n_selected)
        info = {"round": self.round, "n_updates": len(self.results), "n_selected": self.n_selected,
                "clients": sorted(u.cid for u in self.results),
                "round_s": round(srv.now() - self.round_started_at, 4)}
        if self.results and len(self.results) >= need:
            t0 = time.perf_counter()
            w = self.aggregate(srv, self.results)
            info["agg_s"] = round(time.perf_counter() - t0, 4)
            info.update(self.round_info(srv))
            srv.commit(w, info)
        else:
            srv.counters["rounds_skipped"] += 1
            srv.log("round_skipped", min_clients=need, **info)
            self.on_round_skipped(srv, self.results)
        self.round += 1
        self.start_round(srv)

    def round_info(self, srv) -> dict:
        """Extra fields for the commit log (subclasses)."""
        return {}

    def on_round_skipped(self, srv, results: list[Update]) -> None:
        """Accepted updates of a skipped round (fewer than min_clients); subclasses with
        state that the client already committed (SCAFFOLD) must still apply it."""

    def client_config(self, srv, cid: int) -> dict:
        c = self.params.get("client", {})
        out = {"lr": c.get("lr", 0.05), "batch_size": c.get("batch_size", 32), **self.local}
        if self.partial_work:
            out["time_budget_s"] = float(self.work_budget_s)
        return out


class FedAvgWait(FedAvg):
    """FedAvg without a round timeout (see module docstring)."""
    name = "fedavg_wait"

    def __init__(self, params: dict):
        if params.get("round_timeout_s") not in (None, 0, "none"):
            raise ValueError("fedavg_wait has no round timeout; remove round_timeout_s")
        super().__init__({k: v for k, v in params.items() if k != "round_timeout_s"})
