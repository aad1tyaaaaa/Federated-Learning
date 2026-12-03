"""SCAFFOLD: Karimireddy, Kale, Mohri, Reddi, Stich, Suresh, "SCAFFOLD: Stochastic
Controlled Averaging for Federated Learning", ICML 2020, Algorithm 1, option II.

State: server model x and server control c; client controls c_i. All start at 0.
Client i in S (K local steps, step size eta_l), starting from y = x:
    y <- y - eta_l (g_i(y) - c_i + c)                        (each step)
    c_i+ = c_i - c + (x - y) / (K eta_l)                     (option II)
    send dy = y - x  and  dc = c_i+ - c_i;   c_i <- c_i+
Server:
    x <- x + eta_g * (1/|S|) sum_{i in S} dy_i               (uniform, as in the paper)
    c <- c + (|S|/N) * (1/|S|) sum_{i in S} dc_i            (N = total number of clients)

Engine-specific choices:
  * The client sends y (its local weights) instead of dy = y - x: same bytes, and the
    server computes dy from the x it sent. With eta_g = 1 the new model is the uniform
    mean of the y_i, computed exactly like FedAvg(weighting="uniform"), so SCAFFOLD with
    controls frozen at 0 equals that FedAvg bit-for-bit (tested).
  * K is the number of steps the client actually did (n_steps; equal to local_steps unless
    partial work is on). dc and c_i+ are computed in float32 as dc first, then
    c_i+ = c_i + dc, on both sides, so the server's record of c_i stays bit-identical.
  * Payload: every TASK carries c ("c/<param>", same size as the model); every UPDATE
    carries dc ("dc/<param>"). So SCAFFOLD moves 2x the model bytes each way; these bytes
    are counted separately (summary traffic.extra_*).
  * Control-variate consistency under failures. The client commits c_i+ only when the
    server ACKs the update, and discards it on REJECT (the client outbox waits for one of
    the two). The server keeps the authoritative record of every c_i, advanced by each
    accepted dc at acceptance time (the moment it sends the ACK). Clients report a hash
    of their c_i in HELLO and in every UPDATE (the c_i the update was computed with).
      - HELLO hash != record (crash after the server accepted, a lost ACK, a fresh
        container): the next TASK carries the server's c_i ("ci/<param>", header
        resync_state=true) and the client adopts it before training. Logged.
      - UPDATE hash != record: the update is rejected ("control_mismatch": its dc is
        relative to a c_i the server does not have), and the next TASK resyncs.
    The client persists c_i to its state dir (container writable layer), so a restarted
    container keeps it; a new container starts from 0 and is resynced.
  * The server's c is updated at the end of a round from the accepted dc in client-id
    order (deterministic). If FedAvg's min_clients rule skips the round, x is unchanged
    but the accepted dc still update c and the records (the clients already committed
    them), which keeps c = (1/N) sum_i c_i.
  * `freeze_controls = true` keeps every control at 0 (the client does not commit c_i+):
    for the equivalence test only.
  * Rounds, min_clients and the fixed safety timeout are FedAvg's (see fedavg.py).
"""
from __future__ import annotations

import hashlib
from collections import OrderedDict

import numpy as np

from .base import Update
from .fedavg import FedAvg, weighted_average


def zeros_like(weights) -> "OrderedDict[str, np.ndarray]":
    return OrderedDict((k, np.zeros_like(v, dtype=np.float32)) for k, v in weights.items())


def state_hash(state) -> str:
    h = hashlib.sha256()
    for k in sorted(state):
        h.update(k.encode())
        h.update(np.ascontiguousarray(state[k], dtype=np.float32).tobytes())
    return h.hexdigest()[:16]


def client_controls(x, y, c, c_i, K: int, lr: float):
    """Option II: dc = (x - y)/(K lr) - c, then c_i+ = c_i + dc (float32 on both sides)."""
    dc, new = OrderedDict(), OrderedDict()
    for k in x:
        d = (x[k].astype(np.float64) - y[k].astype(np.float64)) / (K * lr) - c[k].astype(np.float64)
        dc[k] = d.astype(np.float32)
        new[k] = c_i[k] + dc[k]
    return dc, new


class Scaffold(FedAvg):
    name = "scaffold"

    def __init__(self, params: dict):
        p = dict(params)
        if p.get("weighting", "uniform") != "uniform":
            raise ValueError("SCAFFOLD averages uniformly (paper); do not set weighting")
        p["weighting"] = "uniform"
        super().__init__(p)
        self.eta_g = float(params.get("server_lr", 1.0))
        self.num_clients = params.get("num_clients")
        self.freeze = bool(params.get("freeze_controls", False))
        self.c = None
        self.records: dict = {}
        self.resync: set = set()
        self._zero_hash = None

    # ---- state -------------------------------------------------------------------------------
    def _init(self, srv) -> None:
        if self.c is None:
            self.c = zeros_like(srv.weights)
            self._zero_hash = state_hash(self.c)

    def record(self, srv, cid: int):
        self._init(srv)
        return self.records.get(cid)

    def record_hash(self, srv, cid: int) -> str:
        r = self.record(srv, cid)
        return self._zero_hash if r is None else state_hash(r)

    def on_hello(self, srv, cid: int, header: dict) -> None:
        h = header.get("state_hash")
        if h != self.record_hash(srv, cid):
            self.resync.add(cid)
            srv.log("control_mismatch", cid=cid, at="hello", client_hash=h, server_hash=self.record_hash(srv, cid))

    def on_start(self, srv) -> None:
        self._init(srv)
        if not self.num_clients:
            self.num_clients = len(srv.clients)
        super().on_start(srv)

    # ---- payloads ----------------------------------------------------------------------------
    def task_payload(self, srv, task):
        self._init(srv)
        extras = {f"c/{k}": v for k, v in self.c.items()}
        header = {}
        if task.cid in self.resync:
            rec = self.record(srv, task.cid) or zeros_like(srv.weights)
            extras.update({f"ci/{k}": v for k, v in rec.items()})
            header["resync_state"] = True
            self.resync.discard(task.cid)
            srv.counters["control_resyncs"] += 1
            srv.log("control_resync", cid=task.cid, task=task.task_id, server_hash=state_hash(rec))
        return header, extras

    def upload_tags(self) -> set:
        return {"dc"}

    def client_config(self, srv, cid: int) -> dict:
        out = super().client_config(srv, cid)
        out["scaffold"] = True
        if self.freeze:
            out["commit_state"] = False
        return out

    # ---- updates -----------------------------------------------------------------------------
    def validate(self, srv, upd: Update):
        r = super().validate(srv, upd)
        if r:
            return r
        if upd.header.get("state_hash") != self.record_hash(srv, upd.cid):
            self.resync.add(upd.cid)
            srv.log("control_mismatch", cid=upd.cid, at="update", client_hash=upd.header.get("state_hash"),
                    server_hash=self.record_hash(srv, upd.cid))
            return "control_mismatch"
        return None

    def on_update(self, srv, upd: Update) -> None:
        # the ACK goes out now and the client commits c_i+ on it: advance the record now
        if not self.freeze:
            rec = self.record(srv, upd.cid) or zeros_like(srv.weights)
            self.records[upd.cid] = OrderedDict((k, rec[k] + upd.extras["dc"][k]) for k in rec)
        super().on_update(srv, upd)

    def _update_c(self, results: list[Update]) -> None:
        if self.freeze or not results:
            return
        N = float(self.num_clients or len(results))
        ordered = sorted(results, key=lambda u: u.cid)
        for k in self.c:
            acc = self.c[k].astype(np.float64)
            for u in ordered:
                acc += u.extras["dc"][k].astype(np.float64) / N  # (|S|/N) * mean(dc)
            self.c[k] = acc.astype(np.float32)

    def aggregate(self, srv, updates: list[Update]):
        ordered = sorted(updates, key=lambda u: u.cid)
        if self.eta_g == 1.0:
            new = weighted_average([(1.0, u.tensors) for u in ordered])
        else:
            mean = weighted_average([(1.0, u.tensors) for u in ordered], dtype=np.float64)
            new = OrderedDict((k, (srv.weights[k].astype(np.float64)
                                   + self.eta_g * (mean[k] - srv.weights[k].astype(np.float64))).astype(np.float32))
                              for k in mean)
        self._update_c(updates)
        return new

    def on_round_skipped(self, srv, results: list[Update]) -> None:
        self._update_c(results)

    def round_info(self, srv) -> dict:
        return {"c_norm": round(float(np.sqrt(sum(float((v.astype(np.float64) ** 2).sum()) for v in self.c.values()))), 6)}
