"""Event-driven FL server (asyncio). Strategy-agnostic: see fl/strategies/base.py.

  python -m fl.server --config /out/server_config.json

Outputs in cfg["out_dir"]:
  events.jsonl   every join/leave/dispatch/accept/reject/expire/commit/eval/stop event
  eval.csv       version, round, t_commit_s, accuracy, loss, bytes_down, bytes_up
                 (t = wall clock since start; bytes = cumulative traffic, all clients, incl.
                 method extras, when that version was committed: accuracy-vs-MB curves)
  summary.json   stop reason, counters, traffic, per-task timing breakdown, final/best accuracy

Clocks. `t` fields are the server's monotonic clock in seconds since the training start.
Per-task timing (dispatch -> client receive -> train -> upload -> server receive) uses
Unix wall-clock time (`time.time()`, CLOCK_REALTIME) on both ends. All containers share
the host kernel and CLOCK_REALTIME is not namespaced, so server and client timestamps come
from the same clock and can be subtracted directly. On real separate devices they could not.

Server config keys (besides seed/model/strategy/out_dir):
  min_clients            connected clients needed before training starts
  start_file             training starts only once this file exists (orchestrator gate)
  max_wall_s             stop with reason time_budget after this long
  eval_every_versions    evaluate every N-th version (default 1)
  eval_min_interval_s    and at most once per this many seconds of wall clock (default 0)
                         Versions skipped by either rule are logged (eval_skipped), and
                         the final model is always evaluated. With an interval, a version
                         skipped because it came too soon is evaluated (if it is still the
                         newest) when the interval has passed, so with asynchronous
                         methods (a commit every few seconds) every run is evaluated about
                         every interval seconds of wall clock and accuracy-vs-time curves
                         of different methods are sampled at matched times (planner,
                         Phase 4; the orchestrator's default is 10 s for async methods).
  eval_set               "val" (held-out part of the train set, for tuning) or "test"
  hb_interval_s          send a HEARTBEAT when nothing was sent for this long (default 2)
  hb_timeout_s           drop a connection when nothing arrived for this long (default 20,
                         0 disables). A paused or blackholed client is detected this way.
  time_budget_s          budget for the accuracy-time area (default max_wall_s; fl/metrics.py)
  target_accuracy        for time-to-target (optional; censored if never reached)
  target_slowdown        {cid: calibrated target slowdown}, for the achieved-slowdown covariate
"""
from __future__ import annotations

import argparse
import asyncio
import collections
import concurrent.futures
import csv
import hashlib
import json
import os
import statistics
import time
from typing import Awaitable, Callable, Optional

import numpy as np

from . import metrics
from . import protocol as P
from .protocol import join_extras, split_extras  # noqa: F401 (re-exported)
from .models import build_model, get_weights, set_weights, weights_nbytes
from .strategies import build_strategy
from .strategies.base import Strategy, Task, Update

SendFn = Callable[[dict, Optional[dict]], Awaitable[int]]

TIMING_KEYS = ("download_s", "queue_s", "compute_s", "upload_s", "turnaround_s")


def derive_seed(run_seed: int, cid: int, k: int) -> int:
    """Training seed for a client's k-th task (k = tasks sent to that client before it).

    Keyed on the client's own task count, not the round: asynchronous methods have no
    global rounds, and a client that misses rounds still gets a fresh seed per task. For
    synchronous FedAvg with fraction 1 and no dropouts, k equals the round number.
    """
    h = hashlib.sha256(f"{run_seed}:{cid}:{k}".encode()).digest()
    return int.from_bytes(h[:4], "big")


class Conn:
    def __init__(self, cid: int, n_samples: int, send: SendFn, close: Callable[[], None], token: object):
        self.cid, self.n_samples, self.send, self.close, self.token = cid, n_samples, send, close, token
        self.connected = True
        self.lock = asyncio.Lock()


class Server:
    def __init__(self, cfg: dict, strategy: Strategy, evaluator=None, out_dir: Optional[str] = None):
        self.cfg = cfg
        self.strategy = strategy
        self.rng = np.random.default_rng(cfg["seed"])
        self.weights = get_weights(build_model(cfg["model"], cfg["seed"]))
        self.model_bytes = weights_nbytes(self.weights)
        self.version = 0
        self.clients: dict[int, Conn] = {}
        self.tasks: dict[int, Task] = {}
        self.n_dispatched: collections.Counter = collections.Counter()
        self._next_task = 0
        self.started = False
        self.stop_reason: Optional[str] = None
        self.stopped = asyncio.Event()
        self.t_start: Optional[float] = None
        self.t_start_unix: Optional[float] = None
        self.counters: collections.Counter = collections.Counter()
        self.bytes_sent = 0
        self.bytes_recv = 0
        self.bytes_extra_sent = 0   # raw bytes of extra tensors (method state), also in bytes_*
        self.bytes_extra_recv = 0
        self.bytes_probe_sent = 0   # state-report probes (PROBE / PROBE_REPLY), also in bytes_*
        self.bytes_probe_recv = 0
        self._probes: dict[int, dict] = {}
        self._next_probe = 0
        self.traffic: dict = collections.defaultdict(lambda: collections.Counter())
        self.accepted_by_client: collections.Counter = collections.Counter()
        self.evaluator = evaluator
        self.eval_every = max(int(cfg.get("eval_every_versions", 1)), 1)
        self.eval_min_interval = float(cfg.get("eval_min_interval_s", 0.0))
        self._last_eval_t: Optional[float] = None
        self._deferred_eval = False
        self.staleness_rows: list[tuple[int, int]] = []   # (cid, staleness) of accepted updates
        self._evaluated: set[int] = set()
        self._last_commit = (0, None, 0.0)  # version, round, t
        self._bytes_at: dict[int, tuple[int, int]] = {0: (0, 0)}  # version -> (down, up) at commit
        self.eval_rows: list[dict] = []
        self.timing_rows: list[dict] = []
        self.commit_rows: list[dict] = []
        self._eval_pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        self._eval_futs: list[asyncio.Future] = []
        self.out_dir = out_dir
        self._events = open(os.path.join(out_dir, "events.jsonl"), "a") if out_dir else None
        self._mem_events: Optional[list] = None if out_dir else []   # in-memory log (tests)

    # ---- strategy-facing API ---------------------------------------------------------------
    def now(self) -> float:
        return 0.0 if self.t_start is None else time.monotonic() - self.t_start

    def connected(self) -> list[int]:
        return sorted(c for c, conn in self.clients.items() if conn.connected)

    def n_samples(self, cid: int) -> int:
        return self.clients[cid].n_samples

    def log(self, event: str, **fields) -> None:
        rec = {"t": round(self.now(), 4) if self.started else None,
               "t_unix": round(time.time(), 4), "ev": event, **fields}
        if self._events:
            self._events.write(json.dumps(rec) + "\n")
            self._events.flush()
        elif self._mem_events is not None:
            self._mem_events.append(rec)

    def call_later(self, delay_s: float, fn: Callable[[], None]) -> None:
        def guarded():
            if not self.stopped.is_set():
                fn()
        asyncio.get_running_loop().call_later(delay_s, guarded)

    def dispatch(self, cid: int, cfg: dict, round_: int, deadline_s: Optional[float] = None,
                 preempt_task: Optional[int] = None) -> Task:
        now = self.now()
        k = self.n_dispatched[cid]
        self.n_dispatched[cid] += 1
        task = Task(self._next_task, cid, round_, self.version, now,
                    None if deadline_s is None else now + float(deadline_s), "outstanding", cfg,
                    k=k, sent_at_unix=time.time())
        self._next_task += 1
        self.tasks[task.task_id] = task
        header = {"type": P.TASK, "task_id": task.task_id, "version": self.version, "round": round_,
                  "k": k, "config": cfg, "seed": derive_seed(self.cfg["seed"], cid, k),
                  "deadline_s": deadline_s, "t_dispatch_unix": task.sent_at_unix}
        hx, extras = self.strategy.task_payload(self, task)
        header.update(hx)
        if preempt_task is not None:
            header["preempt_task"] = preempt_task   # the client drops that task's training (fl/client.py)
        self.log("dispatch", cid=cid, task=task.task_id, round=round_, k=k, version=self.version,
                 deadline_s=deadline_s, **({"preempt_task": preempt_task} if preempt_task is not None else {}),
                 **({"extra_bytes": _nbytes(extras)} if extras else {}))
        self.counters["dispatched"] += 1
        tensors = {**self.weights, **extras} if extras else self.weights
        asyncio.ensure_future(self._send_task(task, header, tensors, _nbytes(extras)))
        if deadline_s is not None:
            self.call_later(float(deadline_s), lambda: self.expire(task.task_id))
        return task

    def expire(self, task_id: int) -> None:
        task = self.tasks.get(task_id)
        if task is None or task.state != "outstanding":
            return
        task.state = "expired"
        self.counters["expired"] += 1
        self.log("task_expired", cid=task.cid, task=task_id, round=task.round)
        self.strategy.on_task_expired(self, task)

    def cancel(self, task_id: int, reason: str) -> None:
        """Strategy-initiated cancellation of an outstanding task (logged with the reason).
        Does not call Strategy.on_task_cancelled: the strategy asked for it."""
        task = self.tasks.get(task_id)
        if task is None or task.state != "outstanding":
            return
        task.state, task.cancel_reason = "cancelled", reason
        self.counters["cancelled"] += 1
        self.log("task_cancelled", cid=task.cid, task=task_id, round=task.round, reason=reason)

    def commit(self, weights, info: dict) -> int:
        self.weights = weights
        self.version += 1
        t = self.now()
        self._bytes_at[self.version] = (self.bytes_sent, self.bytes_recv)
        self.counters["commits"] += 1
        self.log("commit", version=self.version, **info)
        self.commit_rows.append({"version": self.version, "t": t, **info})
        self._last_commit = (self.version, info.get("round"), t)
        due = self.version % self.eval_every == 0 and (
            self._last_eval_t is None or t - self._last_eval_t >= self.eval_min_interval)
        if due:
            self._schedule_eval(self.version, info.get("round"), t, weights)
        else:
            self.counters["eval_skipped"] += 1
            self.log("eval_skipped", version=self.version)
            if (self.eval_min_interval > 0 and not self._deferred_eval and self._last_eval_t is not None
                    and self.version % self.eval_every == 0):
                self._deferred_eval = True
                self.call_later(max(self._last_eval_t + self.eval_min_interval - t, 0.0), self._eval_deferred)
        return self.version

    def _eval_deferred(self) -> None:
        """Interval passed after a skipped commit: evaluate the newest version (at its commit time)."""
        self._deferred_eval = False
        v, r, t = self._last_commit
        if v not in self._evaluated and self.stop_reason is None:
            self.log("eval_deferred", version=v)
            self._schedule_eval(v, r, t, self.weights)

    def stop(self, reason: str) -> None:
        if self.stop_reason is not None:
            return
        self.stop_reason = reason
        self.log("stop", reason=reason, version=self.version)
        v, r, t = self._last_commit
        if self.started and v == self.version and v not in self._evaluated:
            self._schedule_eval(v, r, t, self.weights)  # the final model is always evaluated
        for cid in self.connected():
            asyncio.ensure_future(self._send(cid, {"type": P.BYE, "reason": reason}))
        self.stopped.set()

    # ---- connection events (called by the transport) ----------------------------------------
    def on_hello(self, cid: int, header: dict, send: SendFn, close: Callable[[], None], token: object) -> None:
        old = self.clients.get(cid)
        if old is not None and old.connected:
            self.on_disconnect(cid, old.token, reason="replaced")
            try:
                old.close()
            except Exception:
                pass
        self.clients[cid] = Conn(cid, int(header["n_samples"]), send, close, token)
        self.log("join", cid=cid, n_samples=int(header["n_samples"]), rejoin=old is not None,
                 pending_update=header.get("pending_task"), training_task=header.get("training_task"),
                 **({"state_hash": header["state_hash"]} if header.get("state_hash") else {}))
        self.strategy.on_hello(self, cid, header)
        self.counters["joins"] += 1
        if old is not None:
            self.counters["rejoins"] += 1
        if self.started and self.stop_reason is None:
            self.strategy.on_client_joined(self, cid)
        self.check_start()

    def on_disconnect(self, cid: int, token: object, reason: str = "eof") -> None:
        conn = self.clients.get(cid)
        if conn is None or conn.token is not token or not conn.connected:
            return
        conn.connected = False
        self.log("leave", cid=cid, reason=reason)
        self.counters["leaves"] += 1
        if self.stop_reason is not None:
            return
        for task in list(self.tasks.values()):
            if task.cid == cid and task.state == "outstanding":
                task.state, task.cancel_reason = "cancelled", reason
                self.log("task_cancelled", cid=cid, task=task.task_id, round=task.round, reason=reason)
                self.counters["cancelled"] += 1
                self.strategy.on_task_cancelled(self, task)
        for pid in [k for k, p in self._probes.items() if p["cid"] == cid]:
            del self._probes[pid]                       # never answered on this connection
        self.strategy.on_client_left(self, cid)

    def on_message(self, cid: int, header: dict, tensors: dict, nbytes: int, token: object) -> None:
        conn = self.clients.get(cid)
        if conn is None or conn.token is not token:
            return  # message from a replaced connection
        self.bytes_recv += nbytes
        self.traffic[cid]["up"] += nbytes
        kind = header.get("type")
        if kind == P.UPDATE:
            self.on_update(cid, header, tensors, nbytes)
        elif kind == P.PROBE_REPLY:
            self.on_probe_reply(cid, header, nbytes)
        elif kind != P.HEARTBEAT:
            self.log("unexpected_message", cid=cid, type=kind)

    # ---- state-report probes (ADD, Phase 5.5) -----------------------------------------------
    def probe(self, cid: int, nbytes: int, reply_bytes: int, **info) -> Optional[int]:
        """Send a timed probe: nbytes down, reply_bytes back. The strategy's on_probe_reply gets
        the elapsed time (send start -> reply fully received). Returns the probe id."""
        conn = self.clients.get(cid)
        if conn is None or not conn.connected or self.stop_reason is not None:
            return None
        pid = self._next_probe
        self._next_probe += 1
        self._probes[pid] = {"probe_id": pid, "cid": cid, "sent_at": self.now(), "nbytes": int(nbytes),
                             "reply_bytes": int(reply_bytes), **info}
        header = {"type": P.PROBE, "probe_id": pid, "reply_bytes": int(reply_bytes)}
        tensors = {"p": np.zeros(int(nbytes), np.uint8)} if nbytes else None
        self.counters["probes_sent"] += 1
        asyncio.ensure_future(self._send(cid, header, tensors, probe=True))
        return pid

    def on_probe_reply(self, cid: int, header: dict, nbytes: int) -> None:
        self.bytes_probe_recv += nbytes
        self.traffic[cid]["probe_up"] += nbytes
        p = self._probes.pop(header.get("probe_id"), None)
        if p is None or p["cid"] != cid:
            self.log("probe_unknown", cid=cid, probe=header.get("probe_id"))
            return
        self.counters["probes_answered"] += 1
        p["elapsed_s"] = self.now() - p["sent_at"]
        p["step_s"] = header.get("step_s")
        self.strategy.on_probe_reply(self, cid, p)

    def check_tensors(self, tensors: dict, extras: Optional[dict] = None) -> Optional[str]:
        """Update tensors must match the global model exactly: names, shapes, dtypes, finite.
        Extra tensors ({tag: {param: array}}) must carry exactly the strategy's upload tags,
        and each must match the model like a weight."""
        extras = extras or {}
        if set(tensors) != set(self.weights) or any(tensors[k].shape != self.weights[k].shape for k in tensors):
            return "bad_shape"
        if set(extras) != set(self.strategy.upload_tags()) or any(
                set(e) != set(self.weights) or any(e[k].shape != self.weights[k].shape for k in e)
                for e in extras.values()):
            return "bad_shape"
        every = list(tensors.items()) + [(k, v) for e in extras.values() for k, v in e.items()]
        if any(v.dtype != self.weights[k].dtype for k, v in every):
            return "bad_dtype"
        if not all(np.isfinite(v).all() for _, v in every):
            return "non_finite"
        return None

    def on_update(self, cid: int, header: dict, tensors: dict, nbytes: int) -> None:
        now, now_unix = self.now(), time.time()
        tensors, extras = split_extras(tensors)
        extra_nbytes = sum(_nbytes(e) for e in extras.values())
        self.bytes_extra_recv += extra_nbytes
        self.traffic[cid]["extra_up"] += extra_nbytes
        task = self.tasks.get(header.get("task_id"))
        reason = None
        if self.stop_reason is not None:
            reason = "stopped"
        elif task is None:
            reason = "unknown_task"
        elif task.cid != cid:
            reason = "wrong_client"
        elif task.state in ("done", "rejected"):
            reason = "duplicate"
        elif task.state == "expired":
            reason = "late"
        elif task.state == "cancelled" and (resend := self.strategy.judge_resend(self, task)) is not None:
            # a re-sent update of a cancelled task: the strategy decides (planner fix, Phase 5)
            reason = resend
        elif task.state != "cancelled" and task.deadline_at is not None and now > task.deadline_at:
            self.expire(task.task_id)
            reason = "late"
        elif header.get("base_version") != task.base_version:
            reason = "version_mismatch"
        else:
            reason = self.check_tensors(tensors, extras)
        upd = None
        if reason is None:
            upd = Update(cid, task, header, tensors, now, nbytes, extras)
            reason = self.strategy.validate(self, upd)
        own_outstanding = (task is not None and task.cid == cid and task.state == "outstanding"
                           and reason not in (None, "stopped"))
        timing = self._timing(task, header, now_unix) if task is not None and task.cid == cid else {}
        fields = {"cid": cid, "task": header.get("task_id"), "round": getattr(task, "round", None),
                  "base_version": header.get("base_version"), "version": self.version,
                  "staleness": None if task is None else self.version - task.base_version,
                  "n_steps": header.get("n_steps"), "t_train_s": header.get("t_train_s"),
                  "train_loss": header.get("train_loss"), "bytes": nbytes, **timing,
                  **({"resend_of_cancelled": task.cancel_reason} if task is not None and task.cid == cid
                     and task.state == "cancelled" else {})}
        if reason is not None:
            if own_outstanding:
                # R1: the update was thrown away, so the task is over. Tell the strategy,
                # or a synchronous round would wait for it forever.
                task.state = "rejected"
            self.counters[f"rejected_{reason}"] += 1
            self.log("update_rejected", reason=reason, **fields)
            asyncio.ensure_future(self._send(cid, {"type": P.REJECT, "task_id": header.get("task_id"),
                                                   "reason": reason}))
            if own_outstanding:
                self.strategy.on_task_cancelled(self, task)
            if task is not None and task.cid == cid:
                self.strategy.on_update_rejected(self, task, reason, now)
            return
        if task.state == "cancelled":
            self.counters["accepted_resend"] += 1
        task.state = "done"
        self.counters["accepted"] += 1
        self.accepted_by_client[cid] += 1
        self.staleness_rows.append((cid, self.version - task.base_version))
        if timing:
            self.timing_rows.append({"cid": cid, "task": task.task_id, "round": task.round,
                                     "t_dispatch": task.sent_at, "t_recv": now,
                                     "n_steps": header.get("n_steps"), **timing})
        self.log("update_accepted", **fields)
        asyncio.ensure_future(self._send(cid, {"type": P.ACK, "task_id": task.task_id}))
        self.strategy.on_update(self, upd)

    @staticmethod
    def _timing(task: Task, header: dict, recv_unix: float) -> dict:
        """Per-task breakdown from the client's timestamps (same host clock, see module doc)."""
        tm = header.get("timing") or {}
        try:
            out = {"download_s": tm["recv_done_unix"] - task.sent_at_unix,
                   "queue_s": tm["train_start_unix"] - tm["recv_done_unix"],
                   "compute_s": tm["train_end_unix"] - tm["train_start_unix"],
                   "upload_s": recv_unix - tm["upload_start_unix"],
                   "turnaround_s": recv_unix - task.sent_at_unix,
                   "resent": bool(tm.get("resent"))}
        except (KeyError, TypeError):
            return {"turnaround_s": round(recv_unix - task.sent_at_unix, 4)}
        return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items()}

    # ---- start / stop ---------------------------------------------------------------------------
    def start_gate_open(self) -> bool:
        f = self.cfg.get("start_file")
        return not f or os.path.exists(f)

    def check_start(self) -> None:
        if self.started or self.stop_reason is not None:
            return
        if len(self.connected()) < int(self.cfg.get("min_clients", 1)) or not self.start_gate_open():
            return
        self.started = True
        self.t_start = time.monotonic()
        self.t_start_unix = time.time()
        self.log("start", clients=self.connected(), strategy=self.strategy.describe(),
                 model_bytes=self.model_bytes, t_start_unix=self.t_start_unix,
                 eval_set=self.cfg.get("eval_set"), eval_every_versions=self.eval_every,
                 eval_min_interval_s=self.eval_min_interval)
        self._schedule_eval(0, None, 0.0, self.weights)
        if self.cfg.get("max_wall_s"):
            self.call_later(float(self.cfg["max_wall_s"]), lambda: self.stop("time_budget"))
        self.strategy.on_start(self)

    def timing_summary(self) -> dict:
        """Per-client medians/totals of the task phases, idle waiting, and aggregation time."""
        out: dict = {"clock": "unix time on the shared host clock (see fl/server.py)", "clients": {}}
        by_cid = collections.defaultdict(list)
        for r in self.timing_rows:
            by_cid[r["cid"]].append(r)
        # idle wait: from an accepted update until the next task dispatched to the same client
        dispatch_t = collections.defaultdict(list)
        for t in self.tasks.values():
            dispatch_t[t.cid].append(t.sent_at)
        for cid, rows in sorted(by_cid.items()):
            d = {}
            for k in TIMING_KEYS:
                vals = [r[k] for r in rows if r.get(k) is not None]
                if vals:
                    d[k] = {"median": round(statistics.median(vals), 3), "total": round(sum(vals), 2)}
            idle = []
            for r in rows:
                nxt = [t for t in dispatch_t[cid] if t > r["t_recv"]]
                if nxt:
                    idle.append(min(nxt) - r["t_recv"])
            if idle:
                d["idle_wait_s"] = {"median": round(statistics.median(idle), 3), "total": round(sum(idle), 2)}
            d["n_tasks"] = len(rows)
            out["clients"][str(cid)] = d
        agg = [r["agg_s"] for r in self.commit_rows if r.get("agg_s") is not None]
        if agg:
            out["aggregation_s"] = {"median": round(statistics.median(agg), 4), "total": round(sum(agg), 3)}
        rnd = [r["round_s"] for r in self.commit_rows if r.get("round_s") is not None]
        if rnd:
            out["round_s"] = {"median": round(statistics.median(rnd), 3), "min": round(min(rnd), 3),
                              "max": round(max(rnd), 3)}
        return out

    async def finalize(self) -> dict:
        if self._eval_futs:
            await asyncio.gather(*self._eval_futs)
        self._eval_pool.shutdown(wait=True)
        rows = sorted(self.eval_rows, key=lambda r: r["version"])
        accs = [r["accuracy"] for r in rows if r.get("accuracy") is not None]
        budget = float(self.cfg.get("time_budget_s") or self.cfg.get("max_wall_s") or self.now() or 0)
        summary = {"run_id": self.cfg.get("run_id"), "strategy": self.strategy.describe(),
                   "stop_reason": self.stop_reason, "versions": self.version,
                   "t_end_s": round(self.now(), 3), "t_start_unix": self.t_start_unix,
                   "eval_set": self.cfg.get("eval_set"),
                   "counters": dict(self.counters), "bytes_sent": self.bytes_sent,
                   "bytes_recv": self.bytes_recv, "model_bytes": self.model_bytes,
                   "traffic": {"bytes_down": self.bytes_sent, "bytes_up": self.bytes_recv,
                               "extra_down": self.bytes_extra_sent, "extra_up": self.bytes_extra_recv,
                               "probe_down": self.bytes_probe_sent, "probe_up": self.bytes_probe_recv,
                               "per_client": {str(c): dict(v) for c, v in sorted(self.traffic.items())}},
                   "metrics": {"time_budget_s": budget,
                               "acc_time_area": metrics.acc_time_area(rows, budget),
                               "final_accuracy": accs[-1] if accs else None,
                               "time_to_target": metrics.time_to_target(rows, self.cfg.get("target_accuracy")),
                               "mb_to_target": metrics.mb_to_target(rows, self.cfg.get("target_accuracy")),
                               "accepted_by_client": {str(c): n for c, n in sorted(self.accepted_by_client.items())},
                               "rejected_by_reason": {k[len("rejected_"):]: v for k, v in sorted(self.counters.items())
                                                      if k.startswith("rejected_")},
                               "staleness": metrics.staleness_stats(self.staleness_rows),
                               "achieved_slowdown": metrics.achieved_slowdown(
                                   self.timing_rows, self.cfg.get("target_slowdown"))},
                   "final_accuracy": accs[-1] if accs else None,
                   "final_version_evaluated": rows[-1]["version"] if rows else None,
                   "best_accuracy": max(accs) if accs else None,
                   "timing": self.timing_summary(),
                   "server_cgroup": _cgroup_usage()}
        if self.out_dir:
            with open(os.path.join(self.out_dir, "summary.json"), "w") as f:
                json.dump(summary, f, indent=1)
        if self._events:
            self._events.close()
            self._events = None  # a connection that drops after this is not logged
        return summary

    # ---- internals -------------------------------------------------------------------------------
    async def _send(self, cid: int, header: dict, tensors=None, probe: bool = False) -> bool:
        conn = self.clients.get(cid)
        if conn is None or not conn.connected:
            return False
        try:
            async with conn.lock:
                # Not `self.bytes_sent += await ...`: that reads the counter before the
                # await, so concurrent sends to other clients overwrite each other's counts.
                n = await conn.send(header, tensors)
            self.bytes_sent += n
            self.traffic[cid]["down"] += n
            if probe:
                self.bytes_probe_sent += n
                self.traffic[cid]["probe_down"] += n
            return True
        except (ConnectionError, OSError) as e:
            self.on_disconnect(cid, conn.token, reason=f"send_error:{type(e).__name__}")
            return False

    async def _send_task(self, task: Task, header: dict, weights, extra_nbytes: int = 0) -> None:
        ok = await self._send(task.cid, header, weights)
        if ok:
            self.bytes_extra_sent += extra_nbytes
            self.traffic[task.cid]["extra_down"] += extra_nbytes
        if not ok and task.state == "outstanding":
            task.state, task.cancel_reason = "cancelled", "send_failed"
            self.counters["cancelled"] += 1
            self.log("task_cancelled", cid=task.cid, task=task.task_id, round=task.round, reason="send_failed")
            self.strategy.on_task_cancelled(self, task)

    def _schedule_eval(self, version: int, round_, t: float, weights) -> None:
        self._evaluated.add(version)
        self._last_eval_t = t
        bd, bu = self._bytes_at.get(version, (self.bytes_sent, self.bytes_recv))
        traffic = {"bytes_down": bd, "bytes_up": bu}   # cumulative traffic when `version` was committed
        if self.evaluator is None:
            self.eval_rows.append({"version": version, "round": round_, "t_commit_s": round(t, 4), **traffic})
            return
        loop = asyncio.get_running_loop()
        fut = loop.run_in_executor(self._eval_pool, self.evaluator, weights)

        def done(f, version=version, round_=round_, t=t):
            row = {"version": version, "round": round_, "t_commit_s": round(t, 4), **traffic, **f.result()}
            self.eval_rows.append(row)
            self.log("eval", **row)
            if self.out_dir:
                path = os.path.join(self.out_dir, "eval.csv")
                new = not os.path.exists(path)
                with open(path, "a", newline="") as fh:
                    w = csv.DictWriter(fh, fieldnames=["version", "round", "t_commit_s", "accuracy", "loss",
                                                            "bytes_down", "bytes_up"])
                    if new:
                        w.writeheader()
                    w.writerow({k: row.get(k) for k in w.fieldnames})

        fut.add_done_callback(done)
        self._eval_futs.append(fut)


def _nbytes(tensors: dict) -> int:
    return int(sum(v.nbytes for v in tensors.values()))


def _cgroup_usage() -> dict:
    try:
        from .client import cgroup_usage
        return cgroup_usage()
    except Exception:
        return {}


def make_evaluator(cfg: dict):
    from .data import load_eval_set
    from .train import evaluate
    ev = cfg.get("eval", {})
    x, y = load_eval_set(cfg.get("eval_set", "test"), ev.get("raw_dir", "/data/fashion-mnist"),
                         ev.get("val_path"))
    n = int(ev.get("samples") or len(x))
    x, y = x[:n], y[:n]
    model = build_model(cfg["model"], 0)

    def evaluator(weights):
        set_weights(model, weights)
        return evaluate(model, x, y)
    return evaluator


async def serve_tcp(server: Server, host: str, port: int, grace_s: float = 1.0) -> dict:
    hb_interval = float(server.cfg.get("hb_interval_s", 2.0))
    hb_timeout = float(server.cfg.get("hb_timeout_s", 20.0))

    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        token, cid = object(), None
        last = {"rx": time.monotonic(), "tx": time.monotonic()}
        watchdog = None

        def progress():
            last["rx"] = time.monotonic()

        async def send(h, t=None):
            n = await P.send(writer, h, t)
            last["tx"] = time.monotonic()
            return n

        def abort():
            writer.transport.abort()  # close() would wait for a send buffer that never drains

        async def watch():
            while True:
                await asyncio.sleep(min(hb_interval, hb_timeout) / 2)
                now = time.monotonic()
                if hb_timeout and now - last["rx"] > hb_timeout:
                    server.on_disconnect(cid, token, reason="hb_timeout")
                    abort()
                    return
                conn = server.clients.get(cid)
                if (now - last["tx"] >= hb_interval and conn is not None and conn.token is token
                        and not conn.lock.locked()):
                    asyncio.ensure_future(server._send(cid, {"type": P.HEARTBEAT}))

        try:
            header, _, _ = await P.recv(reader, progress)
            if header.get("type") != P.HELLO:
                return
            cid = int(header["cid"])
            server.on_hello(cid, header, send, abort, token)
            watchdog = asyncio.ensure_future(watch())
            while True:
                header, tensors, n = await P.recv(reader, progress)
                server.on_message(cid, header, tensors, n, token)
        except (asyncio.IncompleteReadError, ConnectionError, OSError, P.ProtocolError) as e:
            if cid is not None:
                server.on_disconnect(cid, token, reason=type(e).__name__)
        finally:
            if watchdog:
                watchdog.cancel()
            writer.close()

    tcp = await asyncio.start_server(handle, host, port)

    async def gate_poller():
        while not server.started and not server.stopped.is_set():
            server.check_start()
            await asyncio.sleep(0.2)
    poller = asyncio.ensure_future(gate_poller())
    await server.stopped.wait()
    await asyncio.sleep(grace_s)  # let BYE frames flush
    poller.cancel()
    tcp.close()
    return await server.finalize()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    a = ap.parse_args()
    with open(a.config) as f:
        cfg = json.load(f)
    import torch
    torch.set_num_threads(int(cfg.get("eval", {}).get("threads", 1)))
    os.makedirs(cfg["out_dir"], exist_ok=True)
    strategy = build_strategy(cfg["strategy"])
    host, port = cfg.get("listen", "0.0.0.0:7000").rsplit(":", 1)

    async def run():
        server = Server(cfg, strategy, make_evaluator(cfg), cfg["out_dir"])
        summary = await serve_tcp(server, host, int(port))
        print(json.dumps(summary), flush=True)
    asyncio.run(run())


if __name__ == "__main__":
    main()
