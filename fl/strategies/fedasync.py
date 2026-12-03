"""FedAsync: Xie, Koyejo, Gupta, "Asynchronous Federated Optimization", 2019
(arXiv:1903.03934), Algorithm 1.

Server (Updater), on receiving (x_new, tau) from a worker, at global step t:
    alpha_t = alpha * s(t - tau)
    x_t     = (1 - alpha_t) x_{t-1} + alpha_t x_new
Worker, given (x_tau, tau): for h in 1..H_min..H_max, draw z ~ D_i and step
    x <- x - gamma * grad[ f(x; z) + (rho/2) ||x - x_tau||^2 ]
and push (x, tau).

Staleness functions s(t - tau) (paper Sec. 5 / experiments):
    constant      s = 1
    polynomial    s = (t - tau + 1)^(-p)                              (paper: s_a with a = p)
    hinge         s = 1                       if t - tau <= b
                  s = 1 / (h (t - tau - b) + 1) otherwise           (paper: s_{a,b} with a = h)
Defaults (planner): polynomial, p = 0.5, alpha = 0.6, rho = 0.005. Hinge defaults
h = 10, b = 4 (the paper's FedAsync+Hinge setting); only used if selected.

Engine-specific choices:
  * t = the server's current global version when the update is processed, tau = the
    version the task was built from, so t - tau is the number of global updates since the
    worker's download (0 for a fresh update; the same "staleness" the server logs).
  * Scheduler: the paper triggers workers periodically; here every client gets a new task
    as soon as its previous update has been processed (no rounds, concurrency = all
    connected clients; fl/strategies/asyncbase.py).
  * Local work: fixed K = `client.local_steps` SGD steps per task (the paper's H, fixed
    rather than drawn from [H_min, H_max]) so every method does equal work per update.
  * Worker regularizer (rho/2)||x - x_tau||^2 reuses the FedProx proximal code path
    (fl/train.py: its gradient rho (x - x_tau) is added at every step, x_tau = the received
    weights, detached). rho = 0 gives plain local SGD.
  * Mixing is computed in float64 per tensor and stored as float32. With alpha_t = 1 the
    result is exactly x_new (a = 1, constant s: "replace the global model"; tested).
  * No alpha decay (the paper mentions optionally decaying alpha over time; not used).
  * `max_staleness` (default none): updates with t - tau above it are rejected as "stale"
    (logged); otherwise stale updates are down-weighted by s, never dropped.
  * Every accepted update is one new global version (one commit).
"""
from __future__ import annotations

import time
from collections import OrderedDict

import numpy as np

from .asyncbase import AsyncStrategy
from .base import Update

STALENESS_FUNCS = ("constant", "polynomial", "hinge")


def staleness_weight(kind: str, staleness: int, p: float = 0.5, h: float = 10.0, b: float = 4.0) -> float:
    d = int(staleness)
    if d < 0:
        raise ValueError("negative staleness")
    if kind == "constant":
        return 1.0
    if kind == "polynomial":
        return float((d + 1) ** (-p))
    if kind == "hinge":
        return 1.0 if d <= b else 1.0 / (h * (d - b) + 1.0)
    raise ValueError(f"staleness function must be one of {STALENESS_FUNCS}, not {kind!r}")


def mix(x: "OrderedDict[str, np.ndarray]", x_new: "OrderedDict[str, np.ndarray]",
        alpha_t: float) -> "OrderedDict[str, np.ndarray]":
    """(1 - alpha_t) x + alpha_t x_new, per tensor in float64, stored in x's dtype."""
    out = OrderedDict()
    for k, v in x.items():
        out[k] = ((1.0 - alpha_t) * v.astype(np.float64)
                  + alpha_t * x_new[k].astype(np.float64)).astype(v.dtype)
    return out


class FedAsync(AsyncStrategy):
    name = "fedasync"

    def __init__(self, params: dict):
        super().__init__(params)
        self.alpha = float(params.get("alpha", 0.6))
        if not 0 < self.alpha <= 1:
            raise ValueError("alpha must be in (0, 1]")
        self.staleness_fn = params.get("staleness_fn", "polynomial")
        if self.staleness_fn not in STALENESS_FUNCS:
            raise ValueError(f"staleness_fn must be one of {STALENESS_FUNCS}")
        self.p = float(params.get("p", 0.5))
        self.h = float(params.get("h", 10.0))
        self.b = float(params.get("b", 4.0))
        self.rho = float(params.get("rho", 0.005))
        if self.rho < 0:
            raise ValueError("rho must be >= 0")

    def s(self, staleness: int) -> float:
        return staleness_weight(self.staleness_fn, staleness, self.p, self.h, self.b)

    def apply(self, srv, upd: Update, staleness: int) -> None:
        t0 = time.perf_counter()
        a_t = self.alpha * self.s(staleness)
        w = mix(srv.weights, upd.tensors, a_t)
        srv.commit(w, {"round": upd.task.base_version, "cid": upd.cid, "staleness": staleness,
                       "alpha_t": round(a_t, 6), "agg_s": round(time.perf_counter() - t0, 4)})

    def client_config(self, srv, cid: int) -> dict:
        out = super().client_config(srv, cid)
        if self.rho:
            out["mu"] = self.rho   # FedProx proximal path: (rho/2)||w - x_tau||^2
        return out
