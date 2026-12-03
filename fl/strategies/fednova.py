"""FedNova: Wang, Liu, Liang, Joshi, Poor, "Tackling the Objective Inconsistency Problem in
Heterogeneous Federated Optimization", NeurIPS 2020 (Sec. 4, eq. (6)-(7)), for vanilla
local SGD.

Client i runs tau_i local SGD steps from x and returns y_i. With vanilla SGD the
normalized gradient is d_i = (x - y_i) / (eta * a_i) with a_i = tau_i (||a_i||_1 = tau_i),
and the server update is

    x <- x - eta * tau_eff * sum_i p_i d_i  =  x - tau_eff * sum_i p_i (x - y_i) / tau_i,
    tau_eff = sum_i p_i tau_i,   p_i = n_i / sum_{j in S} n_j.

With equal tau_i = K this is sum_i p_i y_i, i.e. FedAvg (tested, up to float rounding:
the arithmetic differs). It differs only when tau_i differ, e.g. with `partial_work`
(each client trains for a fixed time budget, so slower clients do fewer steps).

Engine-specific choices:
  * tau_i is the client's reported n_steps (the steps actually done).
  * p_i over the received updates (FedAvg's normalization under timeouts/dropouts).
  * Momentum / proximal variants of a_i are not implemented (vanilla SGD only).
  * Computed in float64 in client-id order, returned as float32.
  * Rounds, min_clients, the fixed safety timeout and partial work are FedAvg's.
"""
from __future__ import annotations

from collections import OrderedDict

import numpy as np

from .base import Update
from .fedavg import FedAvg


class FedNova(FedAvg):
    name = "fednova"

    def __init__(self, params: dict):
        if params.get("weighting", "samples") != "samples":
            raise ValueError("FedNova uses p_i = n_i / n; do not set weighting")
        super().__init__(params)
        self._last = {}

    def aggregate(self, srv, updates: list[Update]):
        ordered = sorted(updates, key=lambda u: u.cid)
        total = float(sum(u.n_samples for u in ordered))
        p = [u.n_samples / total for u in ordered]
        tau = [int(u.header["n_steps"]) for u in ordered]
        tau_eff = sum(pi * ti for pi, ti in zip(p, tau))
        out = OrderedDict()
        for k, xk in srv.weights.items():
            x = xk.astype(np.float64)
            d = np.zeros_like(x)
            for pi, ti, u in zip(p, tau, ordered):
                d += pi * (x - u.tensors[k].astype(np.float64)) / ti
            out[k] = (x - tau_eff * d).astype(np.float32)
        self._last = {"tau": dict(zip((u.cid for u in ordered), tau)), "tau_eff": round(tau_eff, 3)}
        return out

    def round_info(self, srv) -> dict:
        return dict(self._last)
