"""Client-side local training and server-side evaluation."""
from __future__ import annotations

import math
import time

import numpy as np
import torch
import torch.nn.functional as F

from .data import to_tensor_batch


def local_train(model: torch.nn.Module, x: np.ndarray, y: np.ndarray, cfg: dict, seed: int) -> dict:
    """Plain minibatch SGD as in FedAvg (McMahan et al. 2017, Algorithm 1, ClientUpdate).

    cfg: lr, batch_size, and either local_steps (fixed work K per round: the default) or
    local_epochs (E passes over the local data; the last partial batch is kept).
    Determinism: batch order is drawn from `seed`, which the server derives from
    (run seed, client, k = the client's task count), so paired arms see identical batches.
    """
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    model.train()
    opt = torch.optim.SGD(model.parameters(), lr=cfg["lr"])
    b = int(cfg["batch_size"])
    n = len(x)
    if cfg.get("local_steps"):
        total = int(cfg["local_steps"])
    elif cfg.get("local_epochs"):
        total = int(cfg["local_epochs"]) * math.ceil(n / b)
    else:
        raise ValueError("task config needs local_steps or local_epochs")
    steps, loss_sum, t0 = 0, 0.0, time.perf_counter()
    while steps < total:
        perm = rng.permutation(n)
        for i in range(0, n, b):
            if steps >= total:
                break
            idx = perm[i : i + b]
            xb, yb = to_tensor_batch(x[idx]), torch.from_numpy(y[idx].astype(np.int64))
            opt.zero_grad(set_to_none=True)
            loss = F.cross_entropy(model(xb), yb)
            loss.backward()
            opt.step()
            loss_sum += float(loss.item())
            steps += 1
    return {"n_steps": steps, "train_loss": loss_sum / max(steps, 1),
            "t_train_s": time.perf_counter() - t0}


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
