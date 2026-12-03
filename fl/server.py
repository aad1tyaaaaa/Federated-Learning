"""Event-driven FL server (asyncio). Strategy-agnostic: see fl/strategies/base.py.

  python -m fl.server --config /out/server_config.json

Outputs in cfg["out_dir"]:
  events.jsonl   every join/leave/dispatch/accept/reject/expire/commit/stop event
  eval.csv       version, round, t_commit_s, accuracy, loss (t = wall clock since start)
  summary.json   stop reason, counters, traffic, final/best accuracy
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
import time
from typing import Awaitable, Callable, Optional

import numpy as np

from . import protocol as P
from .models import build_model, get_weights, set_weights, weights_nbytes
from .strategies import build_strategy
from .strategies.base import Strategy, Task, Update

SendFn = Callable[[dict, Optional[dict]], Awaitable[int]]


def derive_seed(run_seed: int, cid: int, round_: int) -> int:
    """Per-(client, round) training seed: identical across arms that share a run seed."""
    h = hashlib.sha256(f"{run_seed}:{cid}:{round_}".encode()).digest()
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
        self._next_task = 0
        self.started = False
        self.stop_reason: Optional[str] = None
        self.stopped = asyncio.Event()
        self.t_start: Optional[float] = None
        self.t_start_unix: Optional[float] = None
        self.counters: collections.Counter = collections.Counter()
        self.bytes_sent = 0
        self.bytes_recv = 0
        self.evaluator = evaluator
        self.eval_rows: list[dict] = []
        self._eval_pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        self._eval_futs: list[asyncio.Future] = []
        self.out_dir = out_dir
        self._events = open(os.path.join(out_dir, "events.jsonl"), "a") if out_dir else None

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

    def call_later(self, delay_s: float, fn: Callable[[], None]) -> None:
        def guarded():
            if not self.stopped.is_set():
                fn()
        asyncio.get_running_loop().call_later(delay_s, guarded)

    def dispatch(self, cid: int, cfg: dict, round_: int, deadline_s: Optional[float] = None) -> Task:
        now = self.now()
        task = Task(self._next_task, cid, round_, self.version, now,
                    None if deadline_s is None else now + float(deadline_s), "outstanding", cfg)
        self._next_task += 1
        self.tasks[task.task_id] = task
        header = {"type": P.TASK, "task_id": task.task_id, "version": self.version, "round": round_,
                  "config": cfg, "seed": derive_seed(self.cfg["seed"], cid, round_),
                  "deadline_s": deadline_s}
        self.log("dispatch", cid=cid, task=task.task_id, round=round_, version=self.version,
                 deadline_s=deadline_s)
        self.counters["dispatched"] += 1
        asyncio.ensure_future(self._send_task(task, header, self.weights))
        if deadline_s is not None:
            self.call_later(float(deadline_s), lambda: self._expire(task.task_id))
        return task

    def commit(self, weights, info: dict) -> int:
        self.weights = weights
        self.version += 1
        t = self.now()
        self.counters["commits"] += 1
        self.log("commit", version=self.version, **info)
        self._schedule_eval(self.version, info.get("round"), t, weights)
        return self.version

    def stop(self, reason: str) -> None:
        if self.stop_reason is not None:
            return
        self.stop_reason = reason
        self.log("stop", reason=reason, version=self.version)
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
        self.log("join", cid=cid, n_samples=int(header["n_samples"]), rejoin=old is not None)
        self.counters["joins"] += 1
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
                task.state = "cancelled"
                self.log("task_cancelled", cid=cid, task=task.task_id, round=task.round)
                self.counters["cancelled"] += 1
                self.strategy.on_task_cancelled(self, task)
        self.strategy.on_client_left(self, cid)

    def on_message(self, cid: int, header: dict, tensors: dict, nbytes: int, token: object) -> None:
        conn = self.clients.get(cid)
        if conn is None or conn.token is not token:
            return  # message from a replaced connection
        self.bytes_recv += nbytes
        if header.get("type") == P.UPDATE:
            self.on_update(cid, header, tensors, nbytes)
        else:
            self.log("unexpected_message", cid=cid, type=header.get("type"))

    def on_update(self, cid: int, header: dict, tensors: dict, nbytes: int) -> None:
        now = self.now()
        task = self.tasks.get(header.get("task_id"))
        reason = None
        if self.stop_reason is not None:
            reason = "stopped"
        elif task is None:
            reason = "unknown_task"
        elif task.cid != cid:
            reason = "wrong_client"
        elif task.state == "done":
            reason = "duplicate"
        elif task.state in ("expired", "cancelled", "rejected"):
            reason = "late"
        elif task.deadline_at is not None and now > task.deadline_at:
            self._expire(task.task_id)
            reason = "late"
        elif header.get("base_version") != task.base_version:
            reason = "version_mismatch"
        upd = None
        if reason is None:
            if set(tensors) != set(self.weights) or any(tensors[k].shape != self.weights[k].shape for k in tensors):
                reason = "bad_shape"
            else:
                upd = Update(cid, task, header, tensors, now, nbytes)
                reason = self.strategy.validate(self, upd)
                if reason is not None:
                    task.state = "rejected"
        fields = {"cid": cid, "task": header.get("task_id"), "round": getattr(task, "round", None),
                  "base_version": header.get("base_version"), "version": self.version,
                  "staleness": None if task is None else self.version - task.base_version,
                  "n_steps": header.get("n_steps"), "t_train_s": header.get("t_train_s"),
                  "train_loss": header.get("train_loss"), "bytes": nbytes,
                  "turnaround_s": None if task is None else round(now - task.sent_at, 4)}
        if reason is not None:
            self.counters[f"rejected_{reason}"] += 1
            self.log("update_rejected", reason=reason, **fields)
            asyncio.ensure_future(self._send(cid, {"type": P.REJECT, "task_id": header.get("task_id"),
                                                   "reason": reason}))
            if task is not None and task.state == "rejected" and upd is not None:
                self.strategy.on_task_cancelled(self, task)
            return
        task.state = "done"
        self.counters["accepted"] += 1
        self.log("update_accepted", **fields)
        asyncio.ensure_future(self._send(cid, {"type": P.ACK, "task_id": task.task_id}))
        self.strategy.on_update(self, upd)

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
                 model_bytes=self.model_bytes, t_start_unix=self.t_start_unix)
        self._schedule_eval(0, None, 0.0, self.weights)
        if self.cfg.get("max_wall_s"):
            self.call_later(float(self.cfg["max_wall_s"]), lambda: self.stop("time_budget"))
        self.strategy.on_start(self)

    async def finalize(self) -> dict:
        if self._eval_futs:
            await asyncio.gather(*self._eval_futs)
        self._eval_pool.shutdown(wait=True)
        accs = [r["accuracy"] for r in self.eval_rows if r.get("accuracy") is not None]
        summary = {"run_id": self.cfg.get("run_id"), "strategy": self.strategy.describe(),
                   "stop_reason": self.stop_reason, "versions": self.version,
                   "t_end_s": round(self.now(), 3), "t_start_unix": self.t_start_unix,
                   "counters": dict(self.counters), "bytes_sent": self.bytes_sent,
                   "bytes_recv": self.bytes_recv, "model_bytes": self.model_bytes,
                   "final_accuracy": accs[-1] if accs else None,
                   "best_accuracy": max(accs) if accs else None,
                   "server_cgroup": _cgroup_usage()}
        if self.out_dir:
            with open(os.path.join(self.out_dir, "summary.json"), "w") as f:
                json.dump(summary, f, indent=1)
        if self._events:
            self._events.close()
        return summary

    # ---- internals -------------------------------------------------------------------------------
    def _expire(self, task_id: int) -> None:
        task = self.tasks.get(task_id)
        if task is None or task.state != "outstanding":
            return
        task.state = "expired"
        self.counters["expired"] += 1
        self.log("task_expired", cid=task.cid, task=task_id, round=task.round)
        self.strategy.on_task_expired(self, task)

    async def _send(self, cid: int, header: dict, tensors=None) -> bool:
        conn = self.clients.get(cid)
        if conn is None or not conn.connected:
            return False
        try:
            async with conn.lock:
                # Not `self.bytes_sent += await ...`: that reads the counter before the
                # await, so concurrent sends to other clients overwrite each other's counts.
                n = await conn.send(header, tensors)
            self.bytes_sent += n
            return True
        except (ConnectionError, OSError) as e:
            self.on_disconnect(cid, conn.token, reason=f"send_error:{type(e).__name__}")
            return False

    async def _send_task(self, task: Task, header: dict, weights) -> None:
        ok = await self._send(task.cid, header, weights)
        if not ok and task.state == "outstanding":
            task.state = "cancelled"
            self.counters["cancelled"] += 1
            self.log("task_cancelled", cid=task.cid, task=task.task_id, round=task.round, reason="send_failed")
            self.strategy.on_task_cancelled(self, task)

    def _schedule_eval(self, version: int, round_, t: float, weights) -> None:
        if self.evaluator is None:
            self.eval_rows.append({"version": version, "round": round_, "t_commit_s": round(t, 4)})
            return
        loop = asyncio.get_running_loop()
        fut = loop.run_in_executor(self._eval_pool, self.evaluator, weights)

        def done(f, version=version, round_=round_, t=t):
            row = {"version": version, "round": round_, "t_commit_s": round(t, 4), **f.result()}
            self.eval_rows.append(row)
            self.log("eval", **row)
            if self.out_dir:
                path = os.path.join(self.out_dir, "eval.csv")
                new = not os.path.exists(path)
                with open(path, "a", newline="") as fh:
                    w = csv.DictWriter(fh, fieldnames=["version", "round", "t_commit_s", "accuracy", "loss"])
                    if new:
                        w.writeheader()
                    w.writerow({k: row.get(k) for k in w.fieldnames})

        fut.add_done_callback(done)
        self._eval_futs.append(fut)


def _cgroup_usage() -> dict:
    try:
        from .client import cgroup_usage
        return cgroup_usage()
    except Exception:
        return {}


def make_evaluator(cfg: dict):
    from .data import load_split
    from .train import evaluate
    ev = cfg.get("eval", {})
    x, y = load_split(ev.get("raw_dir", "/data/fashion-mnist"), "test")
    n = int(ev.get("samples", len(x)))
    x, y = x[:n], y[:n]
    model = build_model(cfg["model"], 0)

    def evaluator(weights):
        set_weights(model, weights)
        return evaluate(model, x, y)
    return evaluator


async def serve_tcp(server: Server, host: str, port: int, grace_s: float = 1.0) -> dict:
    async def handle(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        token, cid = object(), None
        try:
            header, _, _ = await P.recv(reader)
            if header.get("type") != P.HELLO:
                return
            cid = int(header["cid"])

            async def send(h, t=None):
                return await P.send(writer, h, t)
            server.on_hello(cid, header, send, writer.close, token)
            while True:
                header, tensors, n = await P.recv(reader)
                server.on_message(cid, header, tensors, n, token)
        except (asyncio.IncompleteReadError, ConnectionError, OSError, P.ProtocolError) as e:
            if cid is not None:
                server.on_disconnect(cid, token, reason=type(e).__name__)
        finally:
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
