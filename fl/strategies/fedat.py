"""FedAT: Chai, Chen, Anwar, Zhao, Zhou, Cheng, "FedAT: A High-Performance and
Communication-Efficient Federated Learning System with Asynchronous Tiers", SC 2021
(arXiv:2010.05958), Algorithm 2 ("FedAT's Training Process").

Tiers m = 1..M (tier 1 fastest) from profiled response latency. Server state: one model
w_tier_m per tier, all initialised to w^0, and update counts T_m = 0, T = sum_m T_m.
    Global model (Eq. 5, WeightedAverage):
        w = w^0                                            if no tier has updated yet
        w = sum_m (T_{M+1-m} / T) w_tier_m                 otherwise
    i.e. tier m is weighted with the count of its mirror tier M+1-m, so the tiers that
    update LESS often get MORE weight (counters the fast tiers' bias).
    Each tier, independently and asynchronously from the other tiers, repeats a
    synchronous FedAvg round: its clients receive the latest global model w, minimise
        h_k(w_k) = F_k(w_k) + (lambda/2) ||w_k - w||^2                      (Eq. 3)
    and the tier model becomes w_tier_m = sum_k (n_k / N_m) w_k (data-size weights over
    the tier's received updates); then T_m += 1 and the global model is recomputed (one
    commit = one new global version).

Engine-specific choices:
  * Tiering (the paper uses TiFL's profiling): a profiling round first sends every
    connected client one normal training task from w^0 and measures its response latency
    (dispatch -> update received, server clock). Clients are sorted by latency and split
    into `n_tiers` (default 2 for our 4 clients) tiers of equal size (fastest first; the
    remainder goes to the slower tiers). The profiling updates only measure latency: they
    are not aggregated (Algorithm 2 starts all tier models at w^0 with T = 0); they still
    count as accepted updates, and are logged as "profiled". Tiers are static after
    profiling (no re-tiering; the paper does not fix a re-tiering period).
  * Literal Eq. 5: while the mirror tier has not updated, a tier's weight is 0. With 2
    tiers, the global model stays w^0 until the slow tier's first round has finished; the
    fast tier's rounds until then start from w^0. Kept as in the paper.
  * lambda (`lam`, the paper's local constraint parameter) default 0.4, the value reported
    in the paper's experiments (from the part of the text not verified verbatim; flagged in
    PROGRESS.md). It reuses the FedProx proximal code path (fl/train.py). Planner decision
    (Phase 5): keep the paper value 0.4, untuned (FedAT is optional).
  * Planner decision (Phase 5): FedAT stays literal (Eq. 5 mirrored weights, start-up
    stall) and appears only in the system-heterogeneity block. With 4 clients / 2 tiers
    the mirrored counts give the slow tier ~0.8 of the global model and the global model
    is w^0 until the slow tier's first round: a legitimate finding about the method at
    this scale, documented in the report.
  * Re-sent updates of cancelled tasks (client reconnects after an outage) are rejected
    like in the synchronous methods (Strategy.judge_resend default): intra-tier rounds
    are synchronous, and the tier round that task belonged to has already finished.
  * Intra-tier rounds wait for every connected member of the tier (no timeout, like
    fedavg_wait); a member that disconnects has its task cancelled and the round finishes
    with the others; a tier with no update in a round is skipped (no T_m change). A tier
    whose members are all disconnected pauses and restarts when one rejoins.
  * No compression: the paper's encoding/compression of uploads is out of scope.
  * Full participation inside a tier (the paper samples clients within a tier).
  * Fixed local work K = `client.local_steps`, lr and batch size as FedAvg.
  * Staleness logged by the server = global versions committed (by other tiers) between a
    tier task's dispatch and its arrival. Never rejected (max_staleness not used).
"""
from __future__ import annotations

import time
from collections import OrderedDict

import numpy as np

from .asyncbase import SYNC_ONLY
from .base import Strategy, Task, Update
from .fedavg import weighted_average


def cross_tier_weights(counts: list[int]) -> list[float]:
    """Eq. 5: tier m (0-based, fastest first) gets T_{M-1-m} / T."""
    T = float(sum(counts))
    if T == 0:
        return []
    M = len(counts)
    return [counts[M - 1 - m] / T for m in range(M)]


def make_tiers(latency: dict[int, float], n_tiers: int) -> list[list[int]]:
    order = sorted(latency, key=lambda c: (latency[c], c))
    n = len(order)
    base, extra = divmod(n, n_tiers)
    # remainder goes to the slower tiers
    sizes = [base + (1 if m >= n_tiers - extra else 0) for m in range(n_tiers)]
    out, i = [], 0
    for s in sizes:
        out.append(sorted(order[i:i + s]))
        i += s
    return [t for t in out if t]


class FedAT(Strategy):
    name = "fedat"
    asynchronous = True

    def __init__(self, params: dict):
        super().__init__(params)
        bad = [k for k in SYNC_ONLY if k in params]
        if bad:
            raise ValueError(f"fedat has no {bad}")
        self.n_tiers = int(params.get("n_tiers", 2))
        self.lam = float(params.get("lam", 0.4))
        c = params.get("client", {})
        self.local = {"local_steps": int(c.get("local_steps", 50))}
        self.phase = "profiling"
        self.profile_tasks: dict[int, int] = {}     # task_id -> cid
        self.latency: dict[int, float] = {}
        self.tiers: list[list[int]] = []
        self.tier_of: dict[int, int] = {}
        self.w0 = None
        self.tier_models: list = []
        self.counts: list[int] = []
        self.pending: dict[int, set] = {}           # tier -> outstanding task ids
        self.results: dict[int, list] = {}
        self.round: dict[int, int] = {}
        self.round_started: dict[int, float] = {}
        self.running: dict[int, bool] = {}

    # ---- profiling -----------------------------------------------------------------------
    def on_start(self, srv) -> None:
        self.w0 = srv.weights
        for cid in srv.connected():
            self._profile(srv, cid)

    def _profile(self, srv, cid: int) -> None:
        t = srv.dispatch(cid, self.client_config(srv, cid), 0)
        self.profile_tasks[t.task_id] = cid

    def _maybe_tier(self, srv) -> None:
        if self.phase != "profiling" or self.profile_tasks:
            return
        if len(self.latency) < 2:
            return
        self.tiers = make_tiers(self.latency, min(self.n_tiers, len(self.latency)))
        self.tier_of = {c: m for m, t in enumerate(self.tiers) for c in t}
        M = len(self.tiers)
        self.tier_models = [self.w0] * M
        self.counts = [0] * M
        self.phase = "training"
        srv.log("tiers", tiers=self.tiers, latency_s={str(c): round(v, 3) for c, v in self.latency.items()})
        for m in range(M):
            self.round[m] = 0
            self._start_tier(srv, m)

    # ---- tiers ---------------------------------------------------------------------------
    def global_model(self):
        w = cross_tier_weights(self.counts)
        if not w:
            return self.w0
        pairs = [(wm, tm) for wm, tm in zip(w, self.tier_models) if wm > 0]
        return weighted_average(pairs)

    def _start_tier(self, srv, m: int) -> None:
        members = [c for c in self.tiers[m] if c in srv.connected()]
        if not members or srv.stop_reason is not None:
            self.running[m] = False
            return
        self.running[m] = True
        self.results[m], self.pending[m] = [], set()
        self.round_started[m] = srv.now()
        srv.log("tier_round_start", tier=m, round=self.round[m], members=members, version=srv.version)
        for cid in members:
            t = srv.dispatch(cid, self.client_config(srv, cid), self.round[m])
            self.pending[m].add(t.task_id)

    def _finish_tier(self, srv, m: int) -> None:
        if self.pending[m]:
            return
        res = self.results[m]
        info = {"round": self.round[m], "tier": m, "n_updates": len(res),
                "clients": sorted(u.cid for u in res),
                "tier_round_s": round(srv.now() - self.round_started[m], 4)}
        if res:
            t0 = time.perf_counter()
            ordered = sorted(res, key=lambda u: u.cid)
            self.tier_models[m] = weighted_average([(float(u.n_samples), u.tensors) for u in ordered])
            self.counts[m] += 1
            w = self.global_model()
            info.update(counts=list(self.counts),
                        tier_weights=[round(x, 4) for x in cross_tier_weights(self.counts)],
                        agg_s=round(time.perf_counter() - t0, 4))
            srv.commit(w, info)
        else:
            srv.counters["rounds_skipped"] += 1
            srv.log("round_skipped", **info)
        self.round[m] += 1
        self._start_tier(srv, m)

    # ---- events --------------------------------------------------------------------------
    def on_update(self, srv, upd: Update) -> None:
        tid = upd.task.task_id
        if tid in self.profile_tasks:
            cid = self.profile_tasks.pop(tid)
            self.latency[cid] = upd.received_at - upd.task.sent_at
            srv.counters["profiling_updates"] += 1
            srv.log("profiled", cid=cid, latency_s=round(self.latency[cid], 3))
            self._maybe_tier(srv)
            return
        m = self.tier_of.get(upd.cid)
        if m is None or tid not in self.pending.get(m, ()):
            return
        self.results[m].append(upd)
        self.pending[m].discard(tid)
        self._finish_tier(srv, m)

    def on_task_cancelled(self, srv, task: Task) -> None:
        if task.task_id in self.profile_tasks:
            cid = self.profile_tasks.pop(task.task_id)
            if cid in srv.connected() and srv.stop_reason is None:
                self._profile(srv, cid)            # rejected while connected: profile again
            self._maybe_tier(srv)                  # disconnected: profiled again on rejoin
            return
        m = self.tier_of.get(task.cid)
        if m is not None and task.task_id in self.pending.get(m, ()):
            self.pending[m].discard(task.task_id)
            self._finish_tier(srv, m)

    on_task_expired = on_task_cancelled

    def on_client_joined(self, srv, cid: int) -> None:
        if self.phase == "profiling":
            if cid not in self.latency and cid not in self.profile_tasks.values():
                self._profile(srv, cid)
            return
        m = self.tier_of.get(cid)
        if m is None:   # joined after tiering: put it in the slowest tier
            m = len(self.tiers) - 1
            self.tiers[m].append(cid)
            self.tier_of[cid] = m
            srv.log("tier_join", cid=cid, tier=m)
        if not self.running.get(m):
            self._start_tier(srv, m)

    def client_config(self, srv, cid: int) -> dict:
        c = self.params.get("client", {})
        out = {"lr": c.get("lr", 0.05), "batch_size": c.get("batch_size", 32), **self.local}
        if self.lam:
            out["mu"] = self.lam   # FedProx proximal path: (lambda/2)||w - w_global||^2
        return out

    def describe(self) -> dict:
        d = super().describe()
        if self.tiers:
            d["tiers"] = self.tiers
            d["counts"] = list(self.counts)
            d["latency_s"] = {str(c): round(v, 3) for c, v in self.latency.items()}
        return d
