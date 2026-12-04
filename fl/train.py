"""Client-side local training and server-side evaluation."""
from __future__ import annotations

import math
import time

import numpy as np
import torch
import torch.nn.functional as F

from .data import to_tensor_batch


def prox_grad_(params: list, anchor: list, mu: float) -> None:
    """Add the gradient of (mu/2)||w - w_t||^2, i.e. mu (w - w_t), to each p.grad in place."""
    for p, a in zip(params, anchor):
        p.grad.add_(p.detach() - a, alpha=mu)


def local_train(model: torch.nn.Module, x: np.ndarray, y: np.ndarray, cfg: dict, seed: int,
                ctx: dict | None = None) -> dict:
    """Minibatch SGD as in FedAvg (McMahan et al. 2017, Algorithm 1, ClientUpdate), with the
    per-method terms of the data-heterogeneity baselines:

    cfg: lr, batch_size, and either local_steps (fixed work K per round: the default) or
    local_epochs (E passes over the local data; the last partial batch is kept).
      mu             FedProx (Li et al. 2020): minimise F_k(w) + (mu/2)||w - w_t||^2 over the
                     trainable parameters; w_t = the received global weights, detached. The
                     term enters as its gradient mu (w - w_t) (prox_grad_). mu = 0 (or absent)
                     skips it, so the step is exactly FedAvg's.
      time_budget_s  partial work (FedProx's gamma-inexact solutions): stop before the next
                     step once this much training time has passed; at least one step is done.
                     n_steps reports the steps actually done.
      _stop          (client-local, not from the wire) a threading.Event: when set, training
                     stops before the next step and the result says aborted=True (SAFA's
                     forced synchronisation of a deprecated client: fl/strategies/safa.py).
    ctx["correction"] SCAFFOLD (Karimireddy et al. 2020): {param: c - c_i}; each step uses
                     g(y) - c_i + c, i.e. this tensor is added to the gradient.
    Determinism: batch order is drawn from `seed`, which the server derives from
    (run seed, client, k = the client's task count), so paired arms see identical batches.
    """
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    model.train()
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.SGD(params, lr=cfg["lr"])
    b = int(cfg["batch_size"])
    n = len(x)
    if cfg.get("local_steps"):
        total = int(cfg["local_steps"])
    elif cfg.get("local_epochs"):
        total = int(cfg["local_epochs"]) * math.ceil(n / b)
    else:
        raise ValueError("task config needs local_steps or local_epochs")
    mu = float(cfg.get("mu") or 0.0)
    anchor = [p.detach().clone() for p in params] if mu else None
    corr = None
    if ctx and ctx.get("correction") is not None:
        names = [k for k, p in model.named_parameters() if p.requires_grad]
        corr = [torch.from_numpy(np.asarray(ctx["correction"][k], dtype=np.float32)) for k in names]
    budget = cfg.get("time_budget_s")
    stop = cfg.get("_stop")
    steps, loss_sum, t0 = 0, 0.0, time.perf_counter()
    stopped_early = aborted = False
    while steps < total and not stopped_early:
        perm = rng.permutation(n)
        for i in range(0, n, b):
            if steps >= total:
                break
            if stop is not None and stop.is_set():
                aborted = stopped_early = True
                break
            if budget is not None and steps > 0 and time.perf_counter() - t0 >= float(budget):
                stopped_early = True
                break
            idx = perm[i : i + b]
            xb, yb = to_tensor_batch(x[idx]), torch.from_numpy(y[idx].astype(np.int64))
            opt.zero_grad(set_to_none=True)
            loss = F.cross_entropy(model(xb), yb)
            loss.backward()
            if anchor is not None:
                prox_grad_(params, anchor, mu)
            if corr is not None:
                for p, c in zip(params, corr):
                    p.grad.add_(c)
            opt.step()
            loss_sum += float(loss.item())
            steps += 1
    out = {"n_steps": steps, "train_loss": loss_sum / max(steps, 1),
           "t_train_s": time.perf_counter() - t0}
    if budget is not None:
        out["stopped_early"] = stopped_early
    if aborted:
        out["aborted"] = True
    return out


@torch.no_grad()
def evaluate(model: torch.nn.Module, x: np.ndarray, y: np.ndarray, batch: int = 1000) -> dict:
    model.eval()
    correct, loss_sum = 0, 0.0
    for i in range(0, len(x), batch):
        xb = to_tensor_batch(x[i : i + batch])
        yb = torch.from_numpy(y[i : i + batch].astype(np.int64))
        out = model(xb)
        loss_sum += float(F.cross_entropy(out, yb, reduction="sum"))
        correct += int((out.argmax(1) == yb).sum())
    return {"accuracy": correct / len(x), "loss": loss_sum / len(x)}
