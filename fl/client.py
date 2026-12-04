"""FL client: connect, wait for TASKs, train locally, send UPDATEs. Survives pauses,
blackholes, kills and reconnects.

  python -m fl.client --server fl6g-server:7000 --cid 0 \
      --shard /data/shards/<partition>/client_0.npz --model mcmahan_cnn

Structure:
  * a connection loop (connect with a timeout, HELLO, then read frames),
  * a worker that trains tasks one at a time in a thread,
  * an outbox: a finished update stays in the outbox until the server answers it with
    ACK or REJECT. If the connection dies first (pause, blackhole, crash of the link), the
    update is re-sent after reconnecting and the server judges it (usually stale/late),
  * a heartbeat/watchdog: send HEARTBEAT when idle; drop the connection if no byte has
    arrived for hb_timeout_s, then reconnect.

Timing (Unix wall clock, same host clock as the server): recv_done, train_start,
train_end, upload_start are sent in every UPDATE header (see fl/server.py).

Preemption (SAFA, Phase 5): a TASK with "preempt_task": <id> replaces that task. If it is
still queued it is skipped; if it is training, training stops before the next step and
its result is discarded (never sent). HELLO carries "training_task" (the task being
trained, if any) next to "pending_task" (a finished update awaiting ACK/REJECT), so the
server knows whether a reconnecting client still has work in progress.

Method state (SCAFFOLD's control variate c_i, see fl/strategies/scaffold.py): HELLO and
every UPDATE carry a hash of c_i. The new c_i+ is committed only on ACK (discarded on
REJECT) and persisted to --state-dir (the container's writable layer), so a restarted
container keeps it. A TASK with resync_state=true carries the server's record of c_i,
which the client adopts before training.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import threading
import time

import numpy as np

import torch

from . import protocol as P
from .data import load_shard
from .models import build_model, get_weights, set_weights
from .protocol import join_extras, split_extras
from .strategies.scaffold import client_controls, state_hash, zeros_like
from .train import local_train


def log(**fields):
    print(json.dumps({"t_unix": round(time.time(), 3), **fields}), flush=True)


def cgroup_usage() -> dict:
    """This container's own peak memory and CPU throttling, read at exit."""
    out = {}
    try:
        with open("/sys/fs/cgroup/memory.peak") as f:
            out["memory_peak_mb"] = round(int(f.read()) / 2**20, 1)
        with open("/sys/fs/cgroup/cpu.stat") as f:
            st = dict(l.split() for l in f)
        out.update(cpu_usage_s=round(int(st["usage_usec"]) / 1e6, 2),
                   nr_throttled=int(st.get("nr_throttled", 0)),
                   throttled_s=round(int(st.get("throttled_usec", 0)) / 1e6, 2))
    except (OSError, KeyError, ValueError):
        pass
    return out


class Client:
    def __init__(self, server: str, cid: int, shard: str, model_name: str, *, train_fn=None,
                 retry_s: float = 1.0, max_retry_s: float = 5.0, connect_timeout_s: float = 5.0,
                 hb_interval_s: float = 2.0, hb_timeout_s: float = 20.0, state_dir: str | None = None):
        self.x, self.y = load_shard(shard)
        self.cid = cid
        self.model = build_model(model_name, 0)
        self.host, port = server.rsplit(":", 1)
        self.port = int(port)
        self.train_fn = train_fn or local_train
        self.retry_s, self.max_retry_s, self.connect_timeout_s = retry_s, max_retry_s, connect_timeout_s
        self.hb_interval_s, self.hb_timeout_s = hb_interval_s, hb_timeout_s
        self.queue: asyncio.Queue = asyncio.Queue()
        self.outbox: dict | None = None    # {"header":..., "weights":...} awaiting ACK/REJECT
        self.writer: asyncio.StreamWriter | None = None
        self.lock = asyncio.Lock()
        self.last_rx = self.last_tx = time.monotonic()
        self.done = asyncio.Event()
        self.current_task: int | None = None      # task being trained
        self.abort = threading.Event()             # set to preempt the current training
        self.skip: set = set()                     # queued task ids that were preempted
        self.last_step_s = None                    # last measured compute time per SGD step (probes)
        self.state_path = os.path.join(state_dir, f"client_{cid}_ci.npz") if state_dir else None
        self.ci = self._load_state()

    # ---- method state (SCAFFOLD c_i) -------------------------------------------------------
    def _load_state(self):
        if self.state_path and os.path.exists(self.state_path):
            with np.load(self.state_path) as z:
                ci = {k: z[k] for k in z.files}
            log(ev="state_loaded", path=self.state_path, state_hash=state_hash(ci))
            return ci
        return zeros_like(get_weights(self.model))

    def set_state(self, ci) -> None:
        self.ci = {k: np.asarray(v, dtype=np.float32) for k, v in ci.items()}
        if self.state_path:
            os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
            tmp = self.state_path + ".tmp.npz"
            np.savez(tmp, **self.ci)
            os.replace(tmp, self.state_path)  # atomic: a crash leaves the old or the new c_i

    # ---- sending -------------------------------------------------------------------------
    async def _send(self, header, tensors=None) -> bool:
        w = self.writer
        if w is None or w.is_closing():
            return False
        try:
            async with self.lock:
                await P.send(w, header, tensors)
            self.last_tx = time.monotonic()
            # drain() returns normally after an abort, so check the connection survived
            return not w.is_closing()
        except (ConnectionError, OSError):
            return False

    async def flush_outbox(self, resent: bool = False) -> None:
        ob = self.outbox
        if ob is None:
            return
        ob["header"]["timing"]["upload_start_unix"] = time.time()
        ob["header"]["timing"]["resent"] = resent or ob.get("tries", 0) > 0
        ob["tries"] = ob.get("tries", 0) + 1
        ok = await self._send(ob["header"], ob["weights"])
        log(ev="update_sent" if ok else "update_send_failed", task=ob["header"]["task_id"],
            resent=ob["header"]["timing"]["resent"])

    # ---- worker --------------------------------------------------------------------------
    async def worker(self) -> None:
        while True:
            header, tensors, recv_done = await self.queue.get()
            if header["task_id"] in self.skip:
                self.skip.discard(header["task_id"])
                log(ev="task_skipped", task=header["task_id"], reason="preempted")
                continue
            self.current_task = header["task_id"]
            self.abort.clear()
            weights, extras = split_extras(tensors)
            set_weights(self.model, weights)
            cfg = header["config"]
            if header.get("resync_state"):
                old = state_hash(self.ci)
                self.set_state(extras["ci"])
                log(ev="state_resync", task=header["task_id"], old_hash=old, new_hash=state_hash(self.ci))
            ctx = None
            if cfg.get("scaffold"):
                c = extras["c"]
                ctx = {"correction": {k: c[k] - self.ci[k] for k in c}}
            t0 = time.time()
            args = (self.model, self.x, self.y, {**cfg, "_stop": self.abort}, header["seed"]) + ((ctx,) if ctx else ())
            stats = await asyncio.to_thread(self.train_fn, *args)
            t1 = time.time()
            self.current_task = None
            if stats.get("n_steps") and stats.get("t_train_s") and not stats.get("aborted"):
                self.last_step_s = float(stats["t_train_s"]) / int(stats["n_steps"])
            if stats.get("aborted"):
                log(ev="training_aborted", task=header["task_id"], n_steps=stats.get("n_steps"))
                continue
            out = get_weights(self.model)
            up_header = {"type": P.UPDATE, "task_id": header["task_id"],
                         "base_version": header["version"], "round": header["round"],
                         "n_samples": int(len(self.x)), **stats,
                         "timing": {"recv_done_unix": recv_done, "train_start_unix": t0,
                                    "train_end_unix": t1}}
            pending = None
            if cfg.get("scaffold"):
                dc, new_ci = client_controls(weights, out, extras["c"], self.ci, stats["n_steps"], cfg["lr"])
                up_header["state_hash"] = state_hash(self.ci)
                out = {**out, **join_extras({"dc": dc})}
                if cfg.get("commit_state", True):
                    pending = new_ci
            self.outbox = {"header": up_header, "weights": out, "pending_state": pending}
            log(ev="trained", task=header["task_id"], round=header["round"], **stats)
            await self.flush_outbox()
            while self.outbox is not None:  # one task at a time: wait for ACK/REJECT
                await asyncio.sleep(0.05)

    # ---- connection ----------------------------------------------------------------------
    async def watchdog(self, writer) -> None:
        while not writer.is_closing():
            await asyncio.sleep(min(self.hb_interval_s, self.hb_timeout_s) / 2)
            now = time.monotonic()
            if self.hb_timeout_s and now - self.last_rx > self.hb_timeout_s:
                log(ev="hb_timeout", silent_s=round(now - self.last_rx, 1))
                writer.transport.abort()
                return
            if now - self.last_tx >= self.hb_interval_s and not self.lock.locked():
                asyncio.ensure_future(self._send({"type": P.HEARTBEAT}))

    def _progress(self):
        self.last_rx = time.monotonic()

    async def session(self, reader, writer) -> bool:
        """One connection. Returns True when the server said BYE."""
        self.writer = writer
        self.last_rx = self.last_tx = time.monotonic()
        hello = {"type": P.HELLO, "cid": self.cid, "n_samples": int(len(self.x)),
                 "pending_task": self.outbox["header"]["task_id"] if self.outbox else None,
                 "training_task": self.current_task,
                 "state_hash": state_hash(self.ci)}
        if not await self._send(hello):
            return False
        # Every task sent on an earlier connection was cancelled by the server when that
        # connection dropped (or at this HELLO), so tasks that never started are dropped.
        # A task already in training still finishes; the server judges its update.
        dropped = []
        while not self.queue.empty():
            dropped.append(self.queue.get_nowait()[0]["task_id"])
        log(ev="connected", pending_task=hello["pending_task"], dropped_queued=dropped)
        wd = asyncio.ensure_future(self.watchdog(writer))
        try:
            if self.outbox is not None:
                asyncio.ensure_future(self.flush_outbox(resent=True))
            while True:
                header, tensors, _ = await P.recv(reader, self._progress)
                kind = header.get("type")
                if kind == P.TASK:
                    pre = header.get("preempt_task")
                    if pre is not None:
                        if self.current_task == pre:
                            self.abort.set()
                        else:
                            self.skip.add(pre)
                        log(ev="preempt", task=pre, by=header["task_id"], training=self.current_task == pre)
                    self.queue.put_nowait((header, tensors, time.time()))
                    log(ev="task_received", task=header["task_id"], round=header["round"],
                        version=header["version"], queued=self.queue.qsize())
                elif kind == P.PROBE:
                    # state report: answer at once (link timing), with the last measured step time
                    asyncio.ensure_future(self._send(
                        {"type": P.PROBE_REPLY, "probe_id": header.get("probe_id"), "step_s": self.last_step_s},
                        {"p": np.zeros(int(header.get("reply_bytes", 0)), np.uint8)} if header.get("reply_bytes") else None))
                elif kind in (P.ACK, P.REJECT):
                    if self.outbox is not None and self.outbox["header"]["task_id"] == header.get("task_id"):
                        if kind == P.ACK and self.outbox.get("pending_state") is not None:
                            self.set_state(self.outbox["pending_state"])  # commit c_i+ only on ACK
                            log(ev="state_committed", task=header.get("task_id"), state_hash=state_hash(self.ci))
                        self.outbox = None
                    log(ev=kind.lower(), task=header.get("task_id"), reason=header.get("reason"))
                elif kind == P.BYE:
                    log(ev="bye", reason=header.get("reason"), **cgroup_usage())
                    return True
        finally:
            wd.cancel()
            self.writer = None
            writer.transport.abort()

    async def run(self) -> None:
        log(ev="init", cid=self.cid, n_samples=len(self.x), threads=torch.get_num_threads())
        worker = asyncio.ensure_future(self.worker())
        delay = self.retry_s
        try:
            while True:
                try:
                    reader, writer = await asyncio.wait_for(
                        asyncio.open_connection(self.host, self.port), self.connect_timeout_s)
                except (OSError, asyncio.TimeoutError) as e:
                    log(ev="connect_failed", error=type(e).__name__, retry_in=delay)
                    await asyncio.sleep(delay)
                    delay = min(delay * 2, self.max_retry_s)
                    continue
                delay = self.retry_s
                try:
                    if await self.session(reader, writer):
                        return
                except (asyncio.IncompleteReadError, ConnectionError, OSError, P.ProtocolError) as e:
                    log(ev="disconnected", error=type(e).__name__, retry_in=delay)
                await asyncio.sleep(delay)
        finally:
            worker.cancel()


async def run_client(server: str, cid: int, shard: str, model_name: str, **kw) -> None:
    await Client(server, cid, shard, model_name, **kw).run()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--cid", type=int, required=True)
    ap.add_argument("--shard", required=True)
    ap.add_argument("--model", default="mcmahan_cnn")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--hb-interval", type=float, default=2.0)
    ap.add_argument("--hb-timeout", type=float, default=20.0)
    ap.add_argument("--state-dir", default="/var/lib/fl6g",
                    help="method state (SCAFFOLD c_i); in the container's writable layer")
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    asyncio.run(run_client(a.server, a.cid, a.shard, a.model,
                           hb_interval_s=a.hb_interval, hb_timeout_s=a.hb_timeout, state_dir=a.state_dir))


if __name__ == "__main__":
    main()
