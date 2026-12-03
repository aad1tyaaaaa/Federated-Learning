from .base import Strategy, Task, Update
from .fedavg import FedAvg, FedAvgWait
from .fednova import FedNova
from .fedprox import FedProx
from .scaffold import Scaffold

REGISTRY = {"fedavg": FedAvg, "fedavg_wait": FedAvgWait, "fedprox": FedProx, "scaffold": Scaffold,
            "fednova": FedNova}


def build_strategy(params: dict) -> Strategy:
    name = params["name"]
    if name not in REGISTRY:
        raise ValueError(f"unknown strategy {name!r}; available: {sorted(REGISTRY)}")
    return REGISTRY[name](params)
