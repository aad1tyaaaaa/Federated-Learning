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
    srv.dispatch(cid, cfg, round_, deadline_s=None) -> Task
    srv.expire(task_id)            expire an outstanding task now (its late update is rejected)
    srv.commit(weights, info)      install new global weights (version += 1, logged, and
                                   evaluated per the server's eval cadence)
    srv.call_later(delay_s, fn)    timer
    srv.log(event, **fields)       append to events.jsonl
    srv.stop(reason)

The server checks every update before the strategy sees it, and rejects these:
    unknown_task, wrong_client,
    duplicate        task already answered (accepted or rejected),
    late             task expired, or arrived after its deadline, or was cancelled while
                     the global model has not moved on,
    stale            task was cancelled (client disconnected) and the global model has
                     moved on since the task's base version,
    version_mismatch the update claims another base version than its task,
    bad_shape / bad_dtype / non_finite   tensors don't match the global model (names,
                     shapes, dtypes) or contain NaN/inf.
Strategy.validate() adds method-specific checks, e.g. staleness.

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


@dataclass
class Update:
    cid: int
    task: Task
    header: dict
    tensors: dict
    received_at: float
    nbytes: int = 0

    @property
    def n_samples(self) -> int:
        return int(self.header["n_samples"])


class Strategy:
    name = "base"

    def __init__(self, params: dict):
        self.params = dict(params)

    # lifecycle ---------------------------------------------------------------------------
    def on_start(self, srv) -> None: ...
    def on_client_joined(self, srv, cid: int) -> None: ...
    def on_client_left(self, srv, cid: int) -> None: ...

    # updates -----------------------------------------------------------------------------
    def validate(self, srv, upd: Update) -> Optional[str]:
        """Return a rejection reason, or None to accept."""
        return None

    def on_update(self, srv, upd: Update) -> None: ...
    def on_task_expired(self, srv, task: Task) -> None: ...
    def on_task_cancelled(self, srv, task: Task) -> None: ...

    # client side -------------------------------------------------------------------------
    def client_config(self, srv, cid: int) -> dict[str, Any]:
        """Training hyperparameters sent to the client with each task."""
        return {}

    def describe(self) -> dict:
        return {"name": self.name, "params": self.params}
