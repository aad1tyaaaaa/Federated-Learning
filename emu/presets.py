"""Composable scenario presets. One run = one preset per axis + method + seed.

  network  stable | moderate | harsh       links per client + timeline
  system   homogeneous | mild | severe     TARGET slowdowns vs the fastest client;
                                           quotas come from the host calibration
  data     Dirichlet alpha: 100 | 0.5 | 0.1  (names iid | moderate | extreme also accepted)

Designed for 4 clients (the 4 emulated Raspberry Pis). Base links span a near and a far
edge device: one-way delay 5/10/20/40 ms, rate 100/50/20/10 Mbit/s, symmetric.

  stable    base links, no loss, no jitter, no outages.
  moderate  base links + jitter (25 % of the one-way delay) + 1 % loss each direction.
  harsh     base links + bandwidth swings and bursty loss from a seeded Gilbert-Elliott
            chain per client (10 s steps; good: 1 % loss; bad: rate x0.2, 5 % loss;
            P(good->bad)=0.15, P(bad->good)=0.25, so ~37.5 % of the time bad and ~2.5 %
            mean loss; softened in Phase 3 from 2 % / 10 %, planner decision), plus outages at fixed times: c1 sleeps 30 s at t=150 s, c2 is
            blackholed for 40 s at t=270 s, c3 sleeps 30 s at t=420 s. With the default
            20 s heartbeat timeout every outage disconnects the client.
"""
from __future__ import annotations

import copy

BASE = [(5, 100), (10, 50), (20, 20), (40, 10)]  # (one-way delay ms, rate Mbit/s) per client

SYSTEM = {"homogeneous": [1, 1, 1, 1], "mild": [1, 1, 2, 4], "severe": [1, 2, 4, 8]}
DATA = {"iid": 100.0, "moderate": 0.5, "extreme": 0.1}

HARSH_GE = {"step_s": 10, "p_gb": 0.15, "p_bg": 0.25,
            "good": {"loss_pct": 1.0}, "bad": {"rate_factor": 0.2, "loss_pct": 5.0}}
HARSH_EVENTS = [{"t": 150, "cid": 1, "action": "sleep", "duration_s": 30},
                {"t": 270, "cid": 2, "action": "blackhole", "duration_s": 40},
                {"t": 420, "cid": 3, "action": "sleep", "duration_s": 30}]


def _base(cid: int) -> dict:
    d, r = BASE[cid % len(BASE)]
    return {"delay_ms": d, "rate_mbit": r}


def network(name: str, n: int) -> tuple[list[tuple[dict, dict]], dict]:
    """(per-client (up, down) base links, timeline config)."""
    if name not in ("stable", "moderate", "harsh"):
        raise ValueError(f"network preset must be stable|moderate|harsh, not {name!r}")
    if n != 4:
        raise ValueError("network presets are defined for 4 clients")
    out = []
    for cid in range(n):
        spec = _base(cid)
        if name == "moderate":
            spec.update(jitter_ms=max(1.0, 0.25 * spec["delay_ms"]), loss_pct=1.0)
        out.append((dict(spec), dict(spec)))
    tl: dict = {}
    if name == "harsh":
        tl = {"gilbert_elliott": [dict(copy.deepcopy(HARSH_GE), cids=list(range(n)))],
              "events": copy.deepcopy(HARSH_EVENTS)}
    return out, tl


def system(name: str, n: int) -> list[float]:
    if name not in SYSTEM:
        raise ValueError(f"system preset must be one of {sorted(SYSTEM)}, not {name!r}")
    if n != len(SYSTEM[name]):
        raise ValueError("system presets are defined for 4 clients")
    return [float(s) for s in SYSTEM[name]]


def alpha(value) -> float:
    if isinstance(value, str):
        if value in DATA:
            return DATA[value]
        value = float(value)
    if float(value) not in DATA.values():
        raise ValueError(f"data preset alpha must be one of {sorted(DATA.values())}")
    return float(value)
