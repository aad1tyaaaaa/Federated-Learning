"""FedBuff: Nguyen, Malik, Zhan, Yousefpour, Rabbat, Malek, Huba, "Federated Learning with
Buffered Asynchronous Aggregation", AISTATS 2022, Algorithm 1.

Clients (concurrency C) train asynchronously from the latest model x_tau they downloaded
and send their update Delta_i = y_i - x_tau. The server, per received update:
    Delta_bar <- Delta_bar + s(staleness_i) * Delta_i,   s(d) = 1 / sqrt(1 + d)
    k <- k + 1
    if k == K:
        x <- x + eta_g * Delta_bar / K        (server optimizer step; plain SGD here)
        Delta_bar <- 0, k <- 0
(The paper writes Delta = x_tau - y and x <- x - eta_g Delta_bar / K; same step.)

Engine-specific choices:
  * Concurrency C = all connected clients (asyncbase.py: a client gets a new task as soon
    as its update is processed, from the latest global model).
  * K_buf (`buffer_size`) default 2: we have 4 clients; K = 4 would wait for (almost)
    everyone like synchronous FedAvg, K = 1 is unbuffered. Planner choice.
  * eta_g (`server_lr`) default 1.0; plain server SGD, no server momentum (the paper also
    reports server momentum / Adam variants; not used). No DP clipping or noise: the
    paper's privacy parts are out of scope.
  * The client sends its trained weights y (same bytes as Delta); the server keeps the
    base model x_tau of every outstanding task and computes Delta = y - x_tau itself in
    float64, so there is one rounding (at the flush, to float32).
  * staleness = number of server model updates (flushes) between the task's download and
    the update's arrival (asyncbase.py). The scale is applied when the update enters the
    buffer.
  * Buffer contents are summed in arrival order (the buffer is defined by arrival).
  * A task cancelled by a disconnect keeps its x_tau (the last KEEP_CANCELLED such tasks),
    so a re-sent update after the client reconnects is buffered with its staleness like
    any other (planner fix, Phase 5); if its x_tau was evicted it is rejected as
    "base_evicted". Expired/rejected tasks drop x_tau at once.
  * At the end of the run, updates still in a partially filled buffer are discarded
    (logged as buffer_discarded).
  * `max_staleness` (default none): too-stale updates are rejected as "stale" (logged).
  * Fixed local work K = `client.local_steps` per task, lr and batch size as FedAvg.
With K_buf = number of clients, zero staleness and eta_g = 1, one flush equals the
uniform FedAvg average of the clients' models (tested).
"""
from __future__ import annotations

import math
import time
from collections import OrderedDict

import numpy as np

from .asyncbase import AsyncStrategy
from .base import Task, Update


KEEP_CANCELLED = 8


def staleness_scale(staleness: int) -> float:
    return 1.0 / math.sqrt(1.0 + int(staleness))


class FedBuff(AsyncStrategy):
    name = "fedbuff"

    def __init__(self, params: dict):
        super().__init__(params)
        self.K = int(params.get("buffer_size", 2))
        if self.K < 1:
            raise ValueError("buffer_size must be >= 1")
        self.eta_g = float(params.get("server_lr", 1.0))
        self.base: dict[int, "OrderedDict[str, np.ndarray]"] = {}   # task_id -> x_tau
        self.buffer: "OrderedDict[str, np.ndarray] | None" = None
        self.members: list[dict] = []
        self.kept: list[int] = []   # cancelled task ids whose x_tau is kept for a re-send

    def on_dispatched(self, srv, task: Task) -> None:
        self.base[task.task_id] = srv.weights   # global weights are replaced, never mutated

    def on_task_dropped(self, srv, task: Task) -> None:
        if task.state == "cancelled" and task.task_id in self.base:
            self.kept.append(task.task_id)
            while len(self.kept) > KEEP_CANCELLED:
                self.base.pop(self.kept.pop(0), None)
            return
        self.base.pop(task.task_id, None)

    def judge_resend(self, srv, task: Task):
        return None if task.task_id in self.base else "base_evicted"

    def apply(self, srv, upd: Update, staleness: int) -> None:
        x_tau = self.base.pop(upd.task.task_id)
        if upd.task.task_id in self.kept:
            self.kept.remove(upd.task.task_id)
        s = staleness_scale(staleness)
        if self.buffer is None:
            self.buffer = OrderedDict((k, np.zeros(v.shape, np.float64)) for k, v in srv.weights.items())
        for k, acc in self.buffer.items():
            acc += s * (upd.tensors[k].astype(np.float64) - x_tau[k].astype(np.float64))
        self.members.append({"cid": upd.cid, "staleness": staleness, "scale": round(s, 6)})
        srv.log("buffered", cid=upd.cid, staleness=staleness, scale=round(s, 6),
                fill=len(self.members), K=self.K)
        if len(self.members) >= self.K:
            self.flush(srv)

    def flush(self, srv) -> None:
        t0 = time.perf_counter()
        w = OrderedDict((k, (v.astype(np.float64) + self.eta_g * self.buffer[k] / self.K).astype(v.dtype))
                        for k, v in srv.weights.items())
        info = {"round": srv.version, "n_updates": len(self.members),
                "clients": [m["cid"] for m in self.members],
                "staleness": [m["staleness"] for m in self.members],
                "agg_s": round(time.perf_counter() - t0, 4)}
        self.buffer, self.members = None, []
        srv.commit(w, info)

    def describe(self) -> dict:
        d = super().describe()
        if self.members:
            d["buffer_discarded"] = len(self.members)
        return d
