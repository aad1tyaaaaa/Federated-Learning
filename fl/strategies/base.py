"""Strategy interface.

The server is event-driven and strategy-agnostic. It owns connections, tasks, versions,
logging and evaluation. A strategy decides *when* to aggregate and *how* to weight
updates, which lets synchronous (FedAvg, FedProx, SCAFFOLD, FedNova, ADD), asynchronous
(FedAsync) and semi-asynchronous (SAFA, FedBuff, FedAT) methods share one server.

Server API available to strategies (see fl/server.py):
    srv.now()                      seconds since training start (wall clock)
    srv.version                    current global model version (int)
    srv.weights                    current global weights (OrderedDict[str, np.ndarray])
    srv.connected()                sorted list of connected client ids
    srv.n_samples(cid)             client's reported local sample count
    srv.rng                        numpy Generator seeded from the run seed
    srv.dispatch(cid, cfg, round_, deadline_s=None, preempt_task=None) -> Task
                                   (preempt_task: the client drops that task's training)
    srv.expire(task_id)            expire an outstanding task now (its late update is rejected)
    srv.cancel(task_id, reason)    cancel an outstanding task (e.g. SAFA's forced sync of a
                                   deprecated client); a re-sent update goes to judge_resend
    srv.commit(weights, info)      install new global weights (version += 1, logged, and
                                   evaluated per the server's eval cadence)
    srv.call_later(delay_s, fn)    timer
    srv.log(event, **fields)       append to events.jsonl
    srv.stop(reason)

The server checks every update before the strategy sees it, and rejects these:
    unknown_task, wrong_client,
    duplicate        task already answered (accepted or rejected),
    late             task expired, or arrived after its deadline,
    (cancelled)      a re-sent update of a task the server cancelled (the client
                     disconnected, e.g. an outage, and re-sends its finished update after
                     reconnecting; or the strategy itself cancelled the task) is judged by
                     Strategy.judge_resend(srv, task) (planner fix, Phase 5). The default,
                     used by the synchronous methods, rejects it: "stale" if the global
                     model has moved on since the task's base version, else "late".
                     Asynchronous methods and SAFA accept it subject to their own
                     staleness rules (Strategy.validate still runs afterwards).
    version_mismatch the update claims another base version than its task,
    bad_shape / bad_dtype / non_finite   tensors don't match the global model (names,
                     shapes, dtypes) or contain NaN/inf.
Strategy.validate() adds method-specific checks, e.g. staleness.

Extra tensors (method state such as SCAFFOLD's control variates) travel in the same
frames as the weights, named "<tag>/<param>" (model parameter names never contain "/"):
    TASK    weights + Strategy.task_payload(srv, task) -> (header fields, {tag/param: array})
    UPDATE  weights + the extras the client's method produces; the server checks that the
            extra tags are exactly Strategy.upload_tags(), and every extra tensor like a
            weight (shape, dtype, finite), then hands them to the strategy as
            Update.extras = {tag: {param: array}}.
Their raw tensor bytes are counted separately (summary: traffic.extra_*), so a method's
extra communication is visible next to the model bytes.

Any rejection of an *outstanding* task that belongs to the sender ends that task:
task.state = "rejected" and Strategy.on_task_cancelled() is called, so a synchronous
round never waits for a task whose update has already been thrown away.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Task:
    task_id: int
    cid: int
    round: int
    base_version: int
    sent_at: float
    deadline_at: Optional[float] = None
    state: str = "outstanding"  # outstanding | done | rejected | expired | cancelled
    config: dict = field(default_factory=dict)
    k: int = 0                  # how many tasks this client had been sent before this one
    sent_at_unix: float = 0.0
    cancel_reason: Optional[str] = None   # why the server/strategy cancelled it (hb_timeout, ...)


@dataclass
class Update:
    cid: int
    task: Task
    header: dict
    tensors: dict
    received_at: float
    nbytes: int = 0
    extras: dict = field(default_factory=dict)

    @property
    def n_samples(self) -> int:
        return int(self.header["n_samples"])


class Strategy:
    name = "base"

    def __init__(self, params: dict):
        self.params = dict(params)

    # lifecycle ---------------------------------------------------------------------------
    def on_hello(self, srv, cid: int, header: dict) -> None:
        """Every HELLO (also before training starts); header may carry client state info."""

    def on_start(self, srv) -> None: ...
    def on_client_joined(self, srv, cid: int) -> None: ...
    def on_client_left(self, srv, cid: int) -> None: ...

    # updates -----------------------------------------------------------------------------
    def validate(self, srv, upd: Update) -> Optional[str]:
        """Return a rejection reason, or None to accept."""
        return None

    def judge_resend(self, srv, task: Task) -> Optional[str]:
        """An update arrived for a task in state "cancelled" (task.cancel_reason says why).
        Return a rejection reason, or None to judge it like any other update (the tensor
        checks and validate() still apply). Default (synchronous methods): reject."""
        return "stale" if srv.version > task.base_version else "late"

    def on_update(self, srv, upd: Update) -> None: ...

    def on_probe_reply(self, srv, cid: int, probe: dict) -> None:
        """A state-report probe (srv.probe) came back: probe has cid, nbytes, reply_bytes,
        sent_at, elapsed_s, step_s (client's last compute time per step) and the caller's info."""

    def on_update_rejected(self, srv, task: Task, reason: str, received_at: float) -> None:
        """An update for this client's own task was rejected (after the server's bookkeeping).
        E.g. ADD observes the true completion time of a late update."""
    def on_task_expired(self, srv, task: Task) -> None: ...
    def on_task_cancelled(self, srv, task: Task) -> None: ...

    # extra payloads (see module docstring) ---------------------------------------------------
    def task_payload(self, srv, task: Task) -> tuple[dict, dict]:
        return {}, {}

    def upload_tags(self) -> set:
        return set()

    # client side -------------------------------------------------------------------------
    def client_config(self, srv, cid: int) -> dict[str, Any]:
        """Training hyperparameters sent to the client with each task."""
        return {}

    def describe(self) -> dict:
        return {"name": self.name, "params": self.params}
