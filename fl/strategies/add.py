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
  * A selected client that misses the deadline (its task expires at D) is still busy with
    that task: it is NOT available in the following rounds until its late update arrives
    (rejected as "late" by the server, logged), and that update's measured completion time
    is recorded as an observation (on_update_rejected). This keeps the estimates honest
    (a censored "> D" would only creep up by epsilon per miss) and matches the paper's
    available set: an MD that is still computing cannot take new parameters. If the client
    disconnects meanwhile, the elapsed time at expiry (a lower bound) is recorded instead.
    FedAvg's preemption of stale tasks is therefore not used by ADD (preempt_stale = False).
  * Available set A = the connected clients at the round start (an outage = out of
    coverage) that are not busy with an expired task. If none is available, the round
    waits (round_wait) and retries every 0.5 s.
  * State reporting (Phase 5.5, planner decision 1a). In the paper every MD reports p_i and
    q_i every round, so the server has a current T_i for ALL MDs. Here, at every round
    start, each available client that was NOT selected (idle) runs a probe with the server
    (srv.probe, PROBE / PROBE_REPLY in fl/protocol.py), probe_delay_s (0.2 s) after the
    round's task sends (so their serialisation on the server is not timed), in two timed
    exchanges:
      t0 = an empty probe (0 bytes each way: latency + framing),
      t1 = probe_bytes (default 256 KiB) down + probe_bytes back.
    The link part of T_i is scaled to the task's sizes,
        T_link = t0 + max(t1 - t0, 0) * (S_down + S_up) / (2 probe_bytes),
    and the compute part is K x the client's last measured time per SGD step (it reports it
    in the reply; from its last trained task), or the calibration prior (`prior_compute_s`,
    from emu/runlength: K t_i) when it has not trained yet:
        T_i(probe) = T_link + K step_s + probe_overhead_s (0.1 s, emu/runlength OVERHEAD_S).
    The probe estimate is one more observation in the client's history (the median of the
    last 3 observations, measured turnarounds and probe estimates alike, is T_i), so an
    unselected client is refreshed within two rounds and a single probe in a bad
    Gilbert-Elliott state is damped like a single slow task. Probe bytes are counted
    separately (summary traffic probe_down / probe_up; also in bytes_down/up and so in
    MB-to-target). Diagnostics: for every accepted update of a client that was probed,
    `add_probe_check` logs measured turnaround / latest probe estimate (describe():
    median ratio). `state_report = false` restores the Phase 5 behaviour.
  * Deadline D is measured from each task's dispatch (the server's task deadline);
    a late update is rejected as "late" (logged), as in FedCS.
  * theta_T and epsilon in seconds (`theta_t_s`, `epsilon_s`). For portability across hosts
    the orchestrator can derive them from the calibrated fastest healthy task time t_fast:
    theta_t_s = theta_rel * t_fast (theta_rel tuned; the paper's 2.5 s on 6-15 s tasks is
    0.17-0.42), epsilon_s = eps_rel * t_fast (default 0.1; the paper gives no value for its
    evaluation). With measured (noisy) T_i, epsilon is the margin that decides whether the
    slowest selected MD makes D at all: on harsh links the same client's turnaround varies
    2x (Phase 5 CHECK: 7.5-15.6 s), so eps_rel is tuned jointly with theta_rel.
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
    preempt_stale = False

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
        self.busy: dict[int, Task] = {}   # cid -> expired task whose late update has not arrived
        self.state_report = bool(params.get("state_report", True))
        self.probe_bytes = int(params.get("probe_bytes", 256 * 1024))
        self.probe_overhead = float(params.get("probe_overhead_s", 0.1))
        self.probe_delay = float(params.get("probe_delay_s", 0.2))
        pc = params.get("prior_compute_s") or {}
        if isinstance(pc, list):
            pc = {i: v for i, v in enumerate(pc)}
        self.prior_compute = {int(k): float(v) for k, v in pc.items() if v is not None}
        self.probing: dict[int, dict] = {}      # cid -> {"t0": ...} while a probe is in flight
        self.last_probe: dict[int, float] = {}  # cid -> latest probe estimate
        self.probe_ratios: list[float] = []     # measured turnaround / latest probe estimate
        self.n_probe_estimates = 0

    def estimate(self, cid: int) -> Optional[float]:
        h = self.hist.get(cid)
        if h:
            return float(statistics.median(h))
        return self.prior.get(cid)

    def select(self, srv) -> list[int]:
        avail = self.available(srv)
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
        if self.state_report:
            idle = [c for c in avail if c not in sel and c not in self.probing]
            for c in idle:
                self.probing[c] = {}
            if idle:   # after the round's task sends, so the timing excludes their serialisation
                srv.call_later(self.probe_delay, lambda: [self.start_probe(srv, c) for c in idle])
        return sorted(sel)

    # ---- state reporting (probes) ---------------------------------------------------------
    def start_probe(self, srv, cid: int) -> None:
        if cid not in self.probing:          # left meanwhile
            return
        if srv.probe(cid, 0, 0, phase=0, round=self.round) is None:
            self.probing.pop(cid, None)

    def on_probe_reply(self, srv, cid: int, probe: dict) -> None:
        st = self.probing.get(cid)
        if st is None:
            return
        if probe.get("phase") == 0:
            st["t0"] = probe["elapsed_s"]
            if srv.probe(cid, self.probe_bytes, self.probe_bytes, phase=1, round=probe.get("round")) is None:
                self.probing.pop(cid, None)
            return
        del self.probing[cid]
        t0, t1 = st.get("t0", 0.0), probe["elapsed_s"]
        s_down = srv.model_bytes + self.extra_bytes(srv)
        link = t0 + max(t1 - t0, 0.0) * (s_down + srv.model_bytes) / (2 * self.probe_bytes)
        k = self.local.get("local_steps")
        step = probe.get("step_s")
        if step is not None and k:
            compute, src = int(k) * float(step), "measured"
        elif cid in self.prior_compute:
            compute, src = self.prior_compute[cid], "prior"
        else:
            srv.log("add_probe", cid=cid, t0_s=round(t0, 4), t1_s=round(t1, 4), estimate_s=None)
            return
        est = link + compute + self.probe_overhead
        self.observe(cid, est)
        self.last_probe[cid] = est
        self.n_probe_estimates += 1
        srv.log("add_probe", cid=cid, t0_s=round(t0, 4), t1_s=round(t1, 4), link_s=round(link, 3),
                compute_s=round(compute, 3), compute_src=src, estimate_s=round(est, 3))

    def extra_bytes(self, srv) -> int:
        return 0   # ADD sends the model only


    def observe(self, cid: int, t: float) -> None:
        self.hist[cid].append(float(t))

    def on_update(self, srv, upd: Update) -> None:
        t = upd.received_at - upd.task.sent_at
        if upd.cid in self.last_probe:
            r = t / self.last_probe.pop(upd.cid)
            self.probe_ratios.append(r)
            srv.log("add_probe_check", cid=upd.cid, turnaround_s=round(t, 3), ratio=round(r, 3))
        self.observe(upd.cid, t)
        super().on_update(srv, upd)

    def on_task_expired(self, srv, task: Task) -> None:
        self.busy[task.cid] = task
        super().on_task_expired(srv, task)

    def on_update_rejected(self, srv, task: Task, reason: str, received_at: float) -> None:
        if self.busy.get(task.cid) is task:
            del self.busy[task.cid]
            if reason == "late":
                self.observe(task.cid, received_at - task.sent_at)   # true completion time
                srv.log("add_late_observed", cid=task.cid, task=task.task_id,
                        t_s=round(received_at - task.sent_at, 3))

    def on_client_left(self, srv, cid: int) -> None:
        self.probing.pop(cid, None)
        t = self.busy.pop(cid, None)
        if t is not None and t.deadline_at is not None:
            self.observe(cid, t.deadline_at - t.sent_at)              # lower bound (censored)
        super().on_client_left(srv, cid)

    def available(self, srv) -> list[int]:
        return [c for c in srv.connected() if c not in self.busy]

    def start_round(self, srv) -> None:
        if (srv.stop_reason is None and self.round < self.rounds and srv.connected()
                and not self.available(srv)):
            if not self._waiting:
                srv.log("round_wait", round=self.round, connected=srv.connected(), busy=sorted(self.busy))
                self._waiting = True
            srv.call_later(0.5, lambda: self.start_round(srv))
            return
        super().start_round(srv)

    def round_info(self, srv) -> dict:
        return {k: v for k, v in self.last.items() if k != "estimates"}

    def describe(self) -> dict:
        d = super().describe()
        d["profiling_rounds"] = self.n_profiling
        d["probe_estimates"] = self.n_probe_estimates
        d["probe_ratio_median"] = (round(statistics.median(self.probe_ratios), 3)
                                   if self.probe_ratios else None)
        d["probe_ratio_n"] = len(self.probe_ratios)
        return d
