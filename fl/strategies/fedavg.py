"""FedAvg: McMahan, Moore, Ramage, Hampson, Agüera y Arcas, "Communication-Efficient
Learning of Deep Networks from Decentralized Data", AISTATS 2017, Algorithm 1.

Server, each round t:
    m = max(C * K, 1);  S_t = random set of m clients
    for k in S_t in parallel: w^k_{t+1} = ClientUpdate(k, w_t)   (E epochs, batch B, lr eta)
    w_{t+1} = sum_{k in S_t} (n_k / m_t) w^k_{t+1},   m_t = sum_{k in S_t} n_k

Engine-specific choices (the paper assumes every selected client returns):
  * K is the set of clients connected when the round starts.
  * A selected client that disconnects has its task cancelled. If `round_deadline_s` is
    set, a task that misses the deadline expires and its late update is rejected. The
    round then aggregates over the updates that did arrive (normalized by their n_k). A
    round with no updates leaves the model unchanged.
  * An update whose base version is not the current global version is rejected as stale
    (cannot happen in a correct synchronous run; kept as a guard).
"""
from __future__ import annotations

import math
from collections import OrderedDict

import numpy as np

from .base import Strategy, Task, Update


def weighted_average(updates: list[tuple[int, "OrderedDict[str, np.ndarray]"]]) -> "OrderedDict[str, np.ndarray]":
    """sum_k (n_k / sum n) * w_k, accumulated in float64, returned as float32."""
    total = float(sum(n for n, _ in updates))
    keys = list(updates[0][1].keys())
    out = OrderedDict()
    for k in keys:
        acc = np.zeros(updates[0][1][k].shape, dtype=np.float64)
        for n, w in updates:
            acc += (n / total) * w[k].astype(np.float64)
        out[k] = acc.astype(np.float32)
    return out


class FedAvg(Strategy):
    name = "fedavg"

    def __init__(self, params: dict):
        super().__init__(params)
        self.rounds = int(params["rounds"])
        self.fraction = float(params.get("fraction", 1.0))
        self.round_deadline_s = params.get("round_deadline_s")
        self.round = 0
        self.pending: set[int] = set()
        self.results: list[Update] = []
        self.round_started_at = 0.0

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
        if not srv.connected():
            srv.log("round_wait", round=self.round, reason="no_clients")
            srv.call_later(1.0, lambda: self.start_round(srv))
            return
        self.round_started_at = srv.now()
        self.results, self.pending = [], set()
        selected = self.select(srv)
        srv.log("round_start", round=self.round, selected=selected, version=srv.version)
        for cid in selected:
            task = srv.dispatch(cid, self.client_config(srv, cid), self.round, self.round_deadline_s)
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
        self.pending.discard(task.task_id)
        self._maybe_finish(srv)

    on_task_cancelled = on_task_expired

    def aggregate(self, srv, updates: list[Update]):
        # Sum in client-id order, not arrival order: floating-point addition is not
        # associative, and arrival order depends on timing, so seeded runs would differ.
        ordered = sorted(updates, key=lambda u: u.cid)
        return weighted_average([(u.n_samples, u.tensors) for u in ordered])

    def _maybe_finish(self, srv) -> None:
        if self.pending:
            return
        info = {"round": self.round, "n_updates": len(self.results),
                "clients": sorted(u.cid for u in self.results),
                "round_s": srv.now() - self.round_started_at}
        if self.results:
            srv.commit(self.aggregate(srv, self.results), info)
        else:
            srv.log("round_empty", **info)
        self.round += 1
        self.start_round(srv)

    def client_config(self, srv, cid: int) -> dict:
        c = self.params.get("client", {})
        return {"lr": c.get("lr", 0.05), "batch_size": c.get("batch_size", 32),
                "local_epochs": c.get("local_epochs", 1), "local_steps": c.get("local_steps")}
