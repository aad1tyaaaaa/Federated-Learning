"""Models and weight conversion helpers."""
from __future__ import annotations

from collections import OrderedDict

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


class McMahanCNN(nn.Module):
    """CNN from McMahan et al. 2017 (FedAvg), MNIST variant: 5x5 conv 32 -> pool ->
    5x5 conv 64 -> pool -> FC 512 -> FC 10. About 1.66 M parameters (6.65 MB fp32)."""

    def __init__(self, num_classes: int = 10):
        super().__init__()
        self.c1 = nn.Conv2d(1, 32, 5, padding=2)
        self.c2 = nn.Conv2d(32, 64, 5, padding=2)
        self.f1 = nn.Linear(64 * 7 * 7, 512)
        self.f2 = nn.Linear(512, num_classes)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.c1(x)), 2)
        x = F.max_pool2d(F.relu(self.c2(x)), 2)
        return self.f2(F.relu(self.f1(x.flatten(1))))


MODELS = {"mcmahan_cnn": McMahanCNN}


def build_model(name: str, seed: int) -> nn.Module:
    torch.manual_seed(seed)
    return MODELS[name]()


Weights = "OrderedDict[str, np.ndarray]"


def get_weights(model: nn.Module) -> "OrderedDict[str, np.ndarray]":
    """Copy of the state_dict as float32 numpy arrays, in state_dict order."""
    return OrderedDict((k, v.detach().cpu().numpy().astype(np.float32, copy=True))
                       for k, v in model.state_dict().items())


def set_weights(model: nn.Module, weights) -> None:
    sd = model.state_dict()
    if list(sd.keys()) != list(weights.keys()):
        raise ValueError("weight keys do not match model")
    model.load_state_dict(OrderedDict((k, torch.from_numpy(np.asarray(v)).to(sd[k].dtype))
                                      for k, v in weights.items()))


def weights_nbytes(weights) -> int:
    return int(sum(v.nbytes for v in weights.values()))
