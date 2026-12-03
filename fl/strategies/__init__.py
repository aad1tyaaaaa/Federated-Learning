from .base import Strategy, Task, Update
from .fedavg import FedAvg

REGISTRY = {"fedavg": FedAvg}


def build_strategy(params: dict) -> Strategy:
    name = params["name"]
    if name not in REGISTRY:
        raise ValueError(f"unknown strategy {name!r}; available: {sorted(REGISTRY)}")
    return REGISTRY[name](params)
