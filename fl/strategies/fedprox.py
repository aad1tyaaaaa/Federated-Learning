"""FedProx: Li, Sahu, Zaheer, Sanjabi, Talwalkar, Smith, "Federated Optimization in
Heterogeneous Networks", MLSys 2020, Algorithm 2.

Each round t the server sends w^t; device k (approximately) minimises

    h_k(w; w^t) = F_k(w) + (mu/2) ||w - w^t||^2

with local SGD, giving a gamma_k^t-inexact solution w_k^{t+1}, and the server averages.
Client side (fl/train.py, local_train): the proximal term over the trainable parameters
enters each SGD step as its gradient mu (w - w^t), with w^t = the received global weights,
detached. mu = 0 skips the term, so FedProx(mu=0) is FedAvg bit-for-bit (tested).

Engine-specific choices:
  * Local work: fixed K steps per task (as FedAvg here). The paper's variable work
    (gamma-inexactness: a device does as much as it can in the round) is `partial_work =
    true` with `work_budget_s`: the client stops at the per-task time budget and sends what
    it has with n_steps. Default OFF.
  * Aggregation: n_k-weighted average over the received updates (FedAvg's rule). The paper
    samples devices with probability p_k = n_k/n and averages uniformly; under full
    participation (C = 1, our setting) both give the same expected update, and the n_k
    weighting is the one used in the paper's own experiments code. Kept identical to
    FedAvg so that mu is the only difference between the two arms.
  * Rounds, min_clients and the fixed safety timeout are FedAvg's (see fedavg.py).
"""
from __future__ import annotations

from .fedavg import FedAvg


class FedProx(FedAvg):
    name = "fedprox"

    def __init__(self, params: dict):
        super().__init__(params)
        if "mu" not in params:
            raise ValueError("fedprox needs mu (the paper's grid: 0.001, 0.01, 0.1, 1)")
        self.mu = float(params["mu"])
        if self.mu < 0:
            raise ValueError("mu must be >= 0")

    def client_config(self, srv, cid: int) -> dict:
        out = super().client_config(srv, cid)
        if self.mu:
            out["mu"] = self.mu
        return out
