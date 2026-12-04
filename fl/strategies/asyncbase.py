"""Shared machinery for the asynchronous methods (FedAsync, FedBuff; FedAT's tiers reuse
the dispatch rules).

There are no rounds. Every connected client always has exactly one task:
  * at the start, every connected client gets a task built from the current global model;
  * when a client's update has been processed (accepted, or rejected, e.g. too stale),
    that client immediately gets a new task from the then-current model;
  * a client that disconnects loses its task (the server cancels it) and gets a new task
    when it reconnects. If it re-sends the finished update of the cancelled task after
    reconnecting (outage while training or uploading), that update is judged like any
    other: accepted with its staleness (staleness-weighted by the method), rejected only
    by `max_staleness` (judge_resend; planner fix, Phase 5). It is applied, and the
    client keeps the new task it got at the rejoin.
So the concurrency is "all connected clients" (FedBuff's concurrency C = number of
clients; FedAsync's scheduler triggers a client as soon as it is free).

Staleness of an update = (global version when the server processes it) - (the version the
task was built from), i.e. how many global model updates happened in between. It is
logged with every accepted/rejected update and summarised in summary.json
(metrics.staleness: mean / p50 / p95 / max, overall and per client).

`max_staleness` (default None = accept every update): an update with staleness above it is
rejected with reason "stale" and logged; the client gets a new task.

Common engine choices:
  * Fixed local work K (`client.local_steps`) per task, as for the synchronous methods,
    so every arm does the same work per update; lr and batch size as FedAvg.
  * The training seed of a task is derived from (run seed, client id, k = that client's
    task count) by the server, so paired arms see identical batches per client task.
  * Stop: the run's wall-clock budget (server max_wall_s), or `max_versions` if set.
  * `round` in the task/commit logs is the global version the task was built from (there
    are no rounds); `version` is the global version as usual.
"""
from __future__ import annotations

from typing import Optional

from .base import Strategy, Task, Update

SYNC_ONLY = ("rounds", "round_timeout_s", "fraction", "partial_work", "work_budget_s", "weighting")


class AsyncStrategy(Strategy):
    name = "async"
    asynchronous = True

    def __init__(self, params: dict):
        super().__init__(params)
        bad = [k for k in SYNC_ONLY if k in params]
        if bad:
            raise ValueError(f"{params.get('name')} is asynchronous and has no {bad}")
        ms = params.get("max_staleness")
        self.max_staleness: Optional[int] = None if ms in (None, "none") else int(ms)
        mv = params.get("max_versions")
        self.max_versions: Optional[int] = int(mv) if mv else None
        c = params.get("client", {})
        self.local = {"local_steps": int(c.get("local_steps", 50))}
        self.outstanding: dict[int, int] = {}   # cid -> task_id

    # ---- dispatch -------------------------------------------------------------------------
    def assign(self, srv, cid: int) -> Optional[Task]:
        if srv.stop_reason is not None or cid not in srv.connected() or cid in self.outstanding:
            return None
        task = srv.dispatch(cid, self.client_config(srv, cid), srv.version)
        self.outstanding[cid] = task.task_id
        self.on_dispatched(srv, task)
        return task

    def on_dispatched(self, srv, task: Task) -> None:
        """Hook: e.g. FedBuff keeps the base model x_tau of every outstanding task."""

    def on_start(self, srv) -> None:
        for cid in srv.connected():
            self.assign(srv, cid)

    def on_client_joined(self, srv, cid: int) -> None:
        self.assign(srv, cid)

    def _task_over(self, srv, task: Task) -> None:
        if self.outstanding.get(task.cid) == task.task_id:
            del self.outstanding[task.cid]
        self.on_task_dropped(srv, task)

    def on_task_dropped(self, srv, task: Task) -> None:
        """Hook: a task ended without an accepted update."""

    def on_task_cancelled(self, srv, task: Task) -> None:
        self._task_over(srv, task)
        self.assign(srv, task.cid)   # rejected while connected -> new task; disconnected -> on rejoin

    on_task_expired = on_task_cancelled

    # ---- updates --------------------------------------------------------------------------
    def judge_resend(self, srv, task: Task) -> Optional[str]:
        """Re-sent update of a cancelled task: no generic rejection; validate() applies
        max_staleness like for every update."""
        return None

    @staticmethod
    def staleness(srv, upd: Update) -> int:
        return int(srv.version - upd.task.base_version)

    def validate(self, srv, upd: Update) -> Optional[str]:
        if self.max_staleness is not None and self.staleness(srv, upd) > self.max_staleness:
            return "stale"
        return None

    def on_update(self, srv, upd: Update) -> None:
        if self.outstanding.get(upd.cid) == upd.task.task_id:
            del self.outstanding[upd.cid]
        self.apply(srv, upd, self.staleness(srv, upd))
        if self.max_versions is not None and srv.version >= self.max_versions:
            srv.stop("max_versions")
            return
        self.assign(srv, upd.cid)

    def apply(self, srv, upd: Update, staleness: int) -> None:
        raise NotImplementedError

    def client_config(self, srv, cid: int) -> dict:
        c = self.params.get("client", {})
        return {"lr": c.get("lr", 0.05), "batch_size": c.get("batch_size", 32), **self.local}
