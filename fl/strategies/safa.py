"""SAFA: Wu, He, Lin, Mao, Maple, Jarvis, "SAFA: a Semi-Asynchronous Protocol for Fast
Federated Learning with Low Overhead", IEEE Trans. Computers 70(5), 2021
(arXiv 1910.01355v4; research/papers/safa_wu2021_arxiv1910.01355.pdf). Checked against
the arXiv text, Sec. III and Algorithms 1-2.

Rounds t = 1, 2, ... Round t starts with the global model w(t-1) (our global version t-1).
Client k's local model has version v_k = the global version it is based on; M_v is the set
of clients with version v.

(1) Lag-tolerant model distribution (Sec. III-A, Eq. 3), at the start of round t:
        w_k(t) = w(t-1)     if k in M_{t-1} (up-to-date) or k in U_{v < t-tau} M_v (deprecated)
        w_k(t) = w_k(t-1)   if k in U_{t-tau <= v < t-1} M_v                      (tolerable)
    Definition 1: up-to-date = completed the previous round (submitted successfully; picked
    or undrafted, Fig. 1). Deprecated = based on a model too stale: v < t - tau.
    Tolerable = neither: it keeps training its local model, nothing is sent to it.
    tau (`lag_tolerance`) is "the only hyper-parameter in SAFA" (C and T_lim are FedAvg's).
    Note: the text says deprecated clients "lag behind ... by more than" tau, Eq. 3 and the
    Fig. 1 example (tau = 2: client D, still on version 0 at the start of round 3, is
    deprecated) say v < t - tau, i.e. a lag (t-1) - v >= tau. We follow Eq. 3 / Fig. 1.
(2) Compensatory First-Come-First-Merge selection (Sec. III-B, Algorithm 1): every client
    trains (selection after training); quota = C * |M|. While |P(t)| < quota and the round
    time < T_lim: an arriving update from k goes to P(t) (picked) if k was not picked in
    round t-1, else to Q(t) (undrafted). If the quota is not met by T_lim, the first
    quota - |P| undrafted (by arrival) are moved to P(t). Clients that did not deliver are
    "crashed" for this round.
(3) Discriminative aggregation (Sec. III-C) with a cache entry w*_k per client:
        Eq. 6  w*_k(t) = w'_k(t) if k in P(t);  w(t-1) if k deprecated at round t;
                         w*_k(t-1) otherwise
        Eq. 7  w(t) = sum_{k=1..m} (n_k / n) w*_k(t)       (all m clients, n = sum n_k)
        Eq. 8  w*_k(t+1) = w'_k(t) if k in Q(t) (bypass -> cache after aggregation);
                           w*_k(t) otherwise
    The cache starts as w(0) for every client (Algorithm 2: "Initializes global model w(0)
    and the cache").

Engine-specific choices (documented in PROGRESS.md, Phase 5):
  * |M| = the clients connected at the start (4) -> quota = ceil(C * 4) = 2 for C = 0.5.
  * T_lim (`t_lim_s`): the paper sets the round time limit per task "considering the client
    performance and data distribution" and assumes an active, connected client finishes its
    task within it (otherwise it is "crashed"). Our rule (orchestrator, t_lim_s = "auto"):
    1.25 x the predicted healthy task time of the slowest client from the host calibration
    (emu/runlength.py; the same prediction as FedAvg's healthy round, which gets 3x as a
    safety timeout). Fixed per run. A round also ends as soon as the quota is met.
  * Client versions: v_k = the base version of the client's current local work (its
    task). A client that delivered in round t-1 is up-to-date; one with no work at all
    (its work was lost) is also sent w(t-1) ("idle").
  * Forced sync of a deprecated client that is still training: its task is cancelled
    (reason "deprecated") and the new task carries `preempt_task`, so the client stops the
    old training before its next step and discards it (fl/client.py). An old update that
    still arrives is rejected as "stale".
  * Outages (our crash model is a disconnect: sleep / blackhole / kill, not a per-round
    coin flip): the server cancels the task, but the client's local work may survive (a
    paused or blackholed client keeps or finishes it). The task stays the client's local
    work with its version. On reconnect, if the client reports that task as still
    training or as a finished update awaiting an answer (HELLO training_task /
    pending_task), it is tolerable and continues; its re-sent update is judged by SAFA's
    own rule (judge_resend + validate: accepted iff not deprecated, i.e. base version
    >= t - tau). A client that reconnects with no work (killed, or idle) gets the
    current global model at once instead of idling until the next round (it has no
    local model to continue). A deprecated client that is offline gets the model when it
    reconnects; its cache entry is replaced by w(t-1) per Eq. 6 meanwhile.
  * A client delivers at most one update per round; if a re-sent old update and a new one
    both arrive in a round, the later replaces the earlier in P/Q.
  * Round end with no update at all (T_lim, nobody delivered): Eq. 6-7 are still applied
    (deprecated entries replaced), a new version is committed, as in Algorithm 2.
  * Aggregation sums cache entries in client-id order (float64, stored float32), so seeded
    runs are reproducible.
  * Fixed local work K = `client.local_steps` per task (the paper uses E epochs); lr and
    batch size as FedAvg. No model compression.
  * Statistics in summary.strategy: SR (Eq. 9: synced clients / (rounds * m)), EUR (Eq. 4:
    |P| / m per round, mean), VV (Eq. 10: mean over rounds of the variance of the versions
    of the updates received in the round), class counts, round close reasons.
"""
from __future__ import annotations

import math
import statistics
import time
from typing import Optional

from .base import Strategy, Task, Update
from .fedavg import weighted_average

SYNC_ONLY = ("round_timeout_s", "partial_work", "work_budget_s", "weighting", "min_clients")


class SAFA(Strategy):
    name = "safa"

    def __init__(self, params: dict):
        super().__init__(params)
        bad = [k for k in SYNC_ONLY if k in params]
        if bad:
            raise ValueError(f"safa has no {bad} (T_lim is t_lim_s; selection is CFCFM)")
        self.tau = int(params.get("lag_tolerance", 5))
        if self.tau < 1:
            raise ValueError("lag_tolerance must be >= 1")
        self.C = float(params.get("fraction", 0.5))
        if not 0 < self.C <= 1:
            raise ValueError("fraction must be in (0, 1]")
        t = params.get("t_lim_s")
        if t in (None, "auto") or float(t) <= 0:
            raise ValueError("safa needs t_lim_s > 0 (the orchestrator resolves 'auto')")
        self.t_lim = float(t)
        self.rounds = int(params.get("rounds", 10**6))
        c = params.get("client", {})
        self.local = {"local_steps": int(c.get("local_steps", 50))}
        self.t = 0
        self.cache: dict[int, dict] = {}
        self.ns: dict[int, int] = {}
        self.work: dict[int, Optional[Task]] = {}
        self.busy_at_hello: dict[int, Optional[int]] = {}
        self.done_prev: set[int] = set()
        self.P_prev: set[int] = set()
        self.P: list[tuple[int, dict, int, float]] = []   # (cid, weights, base version, t)
        self.Q: list[tuple[int, dict, int, float]] = []
        self.dep_now: set[int] = set()
        self.w_prev = None
        self.open = False
        self.round_started_at = 0.0
        self._preempt: dict[int, int] = {}
        self._waiting = False
        self.stats = {"rounds": 0, "synced": 0, "picked": 0, "versions_var": [], "close": {},
                      "classes": {"up_to_date": 0, "tolerable": 0, "deprecated": 0, "idle": 0},
                      "rejoin_continue": 0, "rejoin_sync": 0}

    # ---- helpers -----------------------------------------------------------------------
    @property
    def m(self) -> int:
        return len(self.cache)

    def quota(self) -> int:
        return max(int(math.ceil(self.C * self.m - 1e-9)), 1)

    def deprecated(self, base_version: int, t: Optional[int] = None) -> bool:
        """Eq. 3: v < t - tau (t = current round)."""
        return base_version < (self.t if t is None else t) - self.tau

    def classify(self, cid: int, t: int) -> str:
        if cid in self.done_prev:
            return "up_to_date"
        w = self.work.get(cid)
        if w is None:
            return "idle"
        return "deprecated" if self.deprecated(w.base_version, t) else "tolerable"

    def sync(self, srv, cid: int, preempt: Optional[int] = None) -> Task:
        if preempt is not None:
            self._preempt[cid] = preempt
        task = srv.dispatch(cid, self.client_config(srv, cid), self.t)
        self.work[cid] = task
        self.stats["synced"] += 1
        return task

    def task_payload(self, srv, task: Task):
        pre = self._preempt.pop(task.cid, None)
        return ({"preempt_task": pre} if pre is not None else {}), {}

    # ---- lifecycle ---------------------------------------------------------------------
    def on_hello(self, srv, cid: int, header: dict) -> None:
        self.ns[cid] = int(header["n_samples"])
        tr, pe = header.get("training_task"), header.get("pending_task")
        self.busy_at_hello[cid] = tr if tr is not None else pe

    def on_start(self, srv) -> None:
        for cid in srv.connected():
            self.cache[cid] = srv.weights
        self.start_round(srv)

    def start_round(self, srv) -> None:
        if srv.stop_reason is not None:
            return
        if self.t >= self.rounds:
            srv.stop("rounds_done")
            return
        if not srv.connected():
            if not self._waiting:
                srv.log("round_wait", round=self.t + 1, connected=[])
                self._waiting = True
            srv.call_later(0.5, lambda: self.start_round(srv))
            return
        self._waiting = False
        self.t += 1
        t = self.t
        self.w_prev = srv.weights
        self.dep_now = set()
        classes: dict[str, list[int]] = {"up_to_date": [], "tolerable": [], "deprecated": [], "idle": []}
        connected = set(srv.connected())
        synced = []
        for k in sorted(self.cache):
            cls = self.classify(k, t)
            classes[cls].append(k)
            self.stats["classes"][cls] += 1
            if cls == "tolerable":
                continue
            preempt = None
            if cls == "deprecated":
                self.dep_now.add(k)
                old = self.work.get(k)
                if old is not None and old.state == "outstanding":
                    srv.cancel(old.task_id, "deprecated")
                    preempt = old.task_id
                self.work[k] = None
            if k in connected:
                self.sync(srv, k, preempt)
                synced.append(k)
        self.done_prev = set()
        self.P, self.Q = [], []
        self.open = True
        self.round_started_at = srv.now()
        srv.log("round_start", round=t, version=srv.version, quota=self.quota(), t_lim_s=self.t_lim,
                synced=synced, **classes)
        srv.call_later(self.t_lim, lambda r=t: self._deadline(srv, r))

    def _deadline(self, srv, r: int) -> None:
        if self.open and self.t == r:
            self.close(srv, "t_lim")

    def on_client_joined(self, srv, cid: int) -> None:
        if cid not in self.cache:            # joined after the start: cache entry = w(0)-like
            self.cache[cid] = self.w_prev if self.w_prev is not None else srv.weights
        busy = self.busy_at_hello.get(cid)
        w = self.work.get(cid)
        if w is not None and busy == w.task_id:
            self.stats["rejoin_continue"] += 1
            srv.log("safa_rejoin", cid=cid, action="continue", task=w.task_id, base_version=w.base_version)
            return
        if any(e[0] == cid for e in self.P + self.Q):
            return                           # already delivered this round: synced next round
        self.work[cid] = None
        self.stats["rejoin_sync"] += 1
        srv.log("safa_rejoin", cid=cid, action="sync", lost_task=None if w is None else w.task_id)
        self.sync(srv, cid, preempt=busy)

    def on_task_cancelled(self, srv, task: Task) -> None:
        # Disconnect / failed send: the client's local work may survive (see docstring).
        # A rejected outstanding task (server R1) is over: the client has no work left.
        if task.state == "rejected" and self.work.get(task.cid) is task:
            self.work[task.cid] = None

    on_task_expired = on_task_cancelled

    # ---- updates -----------------------------------------------------------------------
    def judge_resend(self, srv, task: Task) -> Optional[str]:
        if task.cancel_reason == "deprecated" or self.deprecated(task.base_version):
            return "stale"
        if self.work.get(task.cid) is not task:
            return "superseded"
        return None   # validate(): accepted iff not deprecated

    def validate(self, srv, upd: Update) -> Optional[str]:
        if self.deprecated(upd.task.base_version):
            return "stale"
        if self.work.get(upd.cid) is not upd.task:
            return "superseded"
        return None

    def on_update(self, srv, upd: Update) -> None:
        k = upd.cid
        self.work[k] = None
        self.P = [e for e in self.P if e[0] != k]
        self.Q = [e for e in self.Q if e[0] != k]
        entry = (k, upd.tensors, upd.task.base_version, srv.now())
        picked = k not in self.P_prev
        (self.P if picked else self.Q).append(entry)
        srv.log("cfcfm", cid=k, round=self.t, to="picked" if picked else "undrafted",
                base_version=upd.task.base_version, n_picked=len(self.P), quota=self.quota())
        if self.open and len(self.P) >= self.quota():
            self.close(srv, "quota")

    def close(self, srv, why: str) -> None:
        self.open = False
        t0 = time.perf_counter()
        P, Q = list(self.P), list(self.Q)
        quota = self.quota()
        if len(P) < quota:                   # Algorithm 1: fill from Q by arrival time
            Q.sort(key=lambda e: e[3])
            q = quota - len(P)
            P, Q = P + Q[:q], Q[q:]
        p_ids = {e[0] for e in P}
        for k, w, _, _ in P:                 # Eq. 6
            self.cache[k] = w
        for k in self.dep_now - p_ids:
            self.cache[k] = self.w_prev
        order = sorted(self.cache)           # Eq. 7
        w_new = weighted_average([(float(self.ns.get(k) or srv.n_samples(k)), self.cache[k]) for k in order])
        for k, w, _, _ in Q:                 # Eq. 8
            self.cache[k] = w
        versions = [e[2] for e in P + Q]
        delivered = p_ids | {e[0] for e in Q}
        info = {"round": self.t, "picked": sorted(p_ids), "undrafted": sorted(e[0] for e in Q),
                "crashed": sorted(set(self.cache) - delivered), "deprecated": sorted(self.dep_now),
                "close": why, "versions": versions, "n_updates": len(P),
                "round_s": round(srv.now() - self.round_started_at, 4),
                "agg_s": round(time.perf_counter() - t0, 4)}
        self.stats["rounds"] += 1
        self.stats["picked"] += len(P)
        self.stats["close"][why] = self.stats["close"].get(why, 0) + 1
        if len(versions) > 1:
            self.stats["versions_var"].append(statistics.pvariance(versions))
        elif versions:
            self.stats["versions_var"].append(0.0)
        self.done_prev = delivered
        self.P_prev = p_ids
        self.P, self.Q = [], []
        srv.commit(w_new, info)
        self.start_round(srv)

    # ---- client side / summary ---------------------------------------------------------
    def client_config(self, srv, cid: int) -> dict:
        c = self.params.get("client", {})
        return {"lr": c.get("lr", 0.05), "batch_size": c.get("batch_size", 32), **self.local}

    def describe(self) -> dict:
        d = super().describe()
        r, m = self.stats["rounds"], max(self.m, 1)
        vv = self.stats["versions_var"]
        d["stats"] = {"rounds": r, "quota": self.quota() if self.m else None,
                      "SR": round(self.stats["synced"] / (r * m), 4) if r else None,
                      "EUR": round(self.stats["picked"] / (r * m), 4) if r else None,
                      "VV": round(sum(vv) / len(vv), 4) if vv else None,
                      "synced": self.stats["synced"], "classes": self.stats["classes"],
                      "close": self.stats["close"], "rejoin_continue": self.stats["rejoin_continue"],
                      "rejoin_sync": self.stats["rejoin_sync"]}
        return d
