"""ADD: Lee, Ko, Pack, "Adaptive Deadline Determination for Mobile Device Selection in
Federated Learning", IEEE Trans. Vehicular Technology 71(3), 3367-3371, 2022,
doi 10.1109/TVT.2021.3136308 (research/papers/ADD_Lee2022.pdf). Checked against the text.

The paper has no MDP/optimisation formulation: ADD is a greedy per-round algorithm
(Algorithm 1, Sec. III-B) on top of FedAvg-style rounds with a deadline (FedCS-like).

System model (Sec. III-A): at every round the server learns the available MDs A and, from
their reported computation power p_i and channel quality q_i, the expected "parameter
processing time"
        T_i = T_D,i + T_T,i + T_U,i = S / r_D(q_i) + R / p_i + S / r_U(q_i)
(download + training + upload; S = model size, R = required FLOPs).

Algorithm 1 (per round):
    M <- A, M_S <- {}, T* <- 0, T_B <- 0
    repeat
        i* <- argmin_{i in M} T_i ;  T_B <- T_i*
        if T_B - T* < theta_T:  move i* from M to M_S;  T* <- T_B
    until T_B - T* >= theta_T
    D <- T* + epsilon ;  distribute the model to M_S (the round's participants)
i.e. sort by T_i and keep adding the next-fastest MD while its gap to the last selected
one is below theta_T ("tolerated waiting time of the server"). theta_T is environment-
dependent (Sec. IV-A: "an appropriate theta_T should be chosen for a given environment";
2.5 s for T_i means in [6, 15] s); epsilon is "a small time margin" (1 ms in the Fig. 3
example). The round's model is the n_k-weighted FedAvg average of the updates returned by
the deadline D (FedAvg [3] / FedCS [4], which ADD builds on).

Two literal points resolved by the paper's own example (Fig. 3, theta_T = 2, eps = 1,
T = 17, 18, 22, 19 -> MDs 1, 2, 4 selected, D = 20):
  * the fastest MD is always selected: with T* = 0 initially, the test T_B - T* < theta_T
    would otherwise select nobody whenever min T_i >= theta_T (17 >= 2 in the example);
  * gaps are between consecutive sorted times (18 - 17, 19 - 18), not to the fastest.
  (Fig. 3's round t+1 selects at a gap exactly equal to theta_T (5 - 3 = 2); Algorithm 1
  says "<". We follow Algorithm 1; with measured, continuous times ties do not occur.)

Mapping onto what our server can measure (Phase 5; the server cannot query FLOPS/CQI):
  * T_i estimate = median of client i's last `history` (default 3) measured turnaround
    times (dispatch -> update received, the 2a timing; it includes download, queueing,
    training and upload, i.e. the paper's parameter processing time). The median of a few
    damps single samples (Gilbert-Elliott bad states, scheduler noise) while following
    changes within a few tasks.
  * Before a client has any measurement, T_i = the prediction from the host calibration and
    the nominal link of its preset (emu/runlength.py: S/R_down + K t_i + S/R_up + overhead)
    -- exactly the paper's T_D + T_T + T_U model with p_i (calibrated step time) and
    r(q_i) (preset rate) known. The orchestrator passes it as `prior_times_s`. Without it
    (uncalibrated SMOKE runs), a client with no estimate makes the round a profiling round:
    every available client is selected with no deadline.
  * A selected client that misses the deadline (task expired) contributes its elapsed time
    at expiry as an observation (a lower bound of its true time).
  * Available set A = the connected clients at the round start (an outage = out of
    coverage). Unselected clients get no fresh measurement: their estimate stays at their
    last observations (the paper's MDs report fresh state every round; we cannot see
    a channel that recovered without a task). Documented as a limitation.
  * Deadline D is measured from each task's dispatch (the server's task deadline);
    a late update is rejected as "late" (logged), as in FedCS.
  * theta_T and epsilon in seconds (`theta_t_s`, `epsilon_s`). For portability across hosts
    the orchestrator can derive them from the calibrated fastest healthy task time t_fast:
    theta_t_s = theta_rel * t_fast (theta_rel tuned; the paper's 2.5 s on 6-15 s tasks is
    0.17-0.42), epsilon_s = eps_rel * t_fast (default 0.1: our turnaround jitter is a few
    %, up to 10 % on the dev laptop; the paper gives no value for its evaluation).
  * min_clients default 1 (ADD may select a single MD); a round with no update by D is
    skipped (model unchanged), like FedAvg's.
  * Fixed local work K, lr, batch size as FedAvg; fraction / round_timeout_s do not apply.
"""
from __future__ import annotations

import collections
import statistics
from typing import Optional

from .base import Task, Update
from .fedavg import FedAvg


def add_deadline(times: dict, theta: float, eps: float) -> tuple[list, float, float]:
    """Algorithm 1. times: {cid: T_i}. Returns (selected ids in selection order, T*, D)."""
    order = sorted(times.items(), key=lambda kv: (kv[1], kv[0]))
    sel, t_star = [], 0.0
    for cid, tb in order:
        if sel and tb - t_star >= theta:
            break
        sel.append(cid)
        t_star = float(tb)
    return sel, t_star, t_star + eps


class ADD(FedAvg):
    name = "add"

    def __init__(self, params: dict):
        bad = [k for k in ("round_timeout_s", "fraction", "partial_work") if k in params]
        if bad:
            raise ValueError(f"add has no {bad}: the deadline is adaptive (Algorithm 1)")
        p = {"min_clients": 1, **params}
        super().__init__(p)
        th, ep = params.get("theta_t_s"), params.get("epsilon_s")
        if th in (None, "auto") or ep in (None, "auto"):
            raise ValueError("add needs theta_t_s and epsilon_s in seconds (the orchestrator resolves 'auto')")
        self.theta, self.eps = float(th), float(ep)
        if self.theta <= 0 or self.eps < 0:
            raise ValueError("theta_t_s must be > 0 and epsilon_s >= 0")
        self.hist_len = int(params.get("history", 3))
        prior = params.get("prior_times_s") or {}
        if isinstance(prior, list):
            prior = {i: v for i, v in enumerate(prior)}
        self.prior = {int(k): float(v) for k, v in prior.items() if v is not None}
        self.hist: dict[int, collections.deque] = collections.defaultdict(
            lambda: collections.deque(maxlen=self.hist_len))
        self.last: dict = {}
        self.n_profiling = 0

    def estimate(self, cid: int) -> Optional[float]:
        h = self.hist.get(cid)
        if h:
            return float(statistics.median(h))
        return self.prior.get(cid)

    def select(self, srv) -> list[int]:
        avail = srv.connected()
        est = {c: self.estimate(c) for c in avail}
        if any(v is None for v in est.values()):
            self.n_profiling += 1
            self.round_timeout_s = None
            self.last = {"profiling": True, "estimates": {str(c): v for c, v in est.items()}}
            return sorted(avail)
        sel, t_star, d = add_deadline(est, self.theta, self.eps)
        self.round_timeout_s = round(d, 3)
        self.last = {"deadline_s": round(d, 3), "t_star_s": round(t_star, 3), "selected": sorted(sel),
                     "estimates": {str(c): round(v, 3) for c, v in sorted(est.items())}}
        srv.log("add_deadline", round=self.round, **self.last)
        return sorted(sel)

    def observe(self, cid: int, t: float) -> None:
        self.hist[cid].append(float(t))

    def on_update(self, srv, upd: Update) -> None:
        self.observe(upd.cid, upd.received_at - upd.task.sent_at)
        super().on_update(srv, upd)

    def on_task_expired(self, srv, task: Task) -> None:
        self.observe(task.cid, srv.now() - task.sent_at)   # lower bound (censored)
        super().on_task_expired(srv, task)

    def round_info(self, srv) -> dict:
        return {k: v for k, v in self.last.items() if k != "estimates"}

    def describe(self) -> dict:
        d = super().describe()
        d["profiling_rounds"] = self.n_profiling
        return d
