"""Link emulation inside a client container's network namespace (never on host interfaces).

A link has an uplink (client -> server) and a downlink (server -> client) spec:
    {"delay_ms": 50, "jitter_ms": 5, "loss_pct": 1.0, "rate_mbit": 10}
Any field may be missing. The uplink is shaped on eth0 egress. The downlink is shaped on
ifb0, which receives eth0's ingress through a u32 redirect. Each direction is a netem
qdisc (delay/jitter/loss) with an optional tbf child (rate).
"""
from __future__ import annotations

TBF_BURST = "32kbit"
TBF_LATENCY = "400ms"


def _qdisc_cmds(dev: str, spec: dict) -> list[list[str]]:
    netem = []
    if spec.get("delay_ms"):
        netem += ["delay", f"{spec['delay_ms']}ms"]
        if spec.get("jitter_ms"):
            netem += [f"{spec['jitter_ms']}ms", "distribution", "normal"]
    if spec.get("loss_pct"):
        netem += ["loss", f"{spec['loss_pct']}%"]
    rate = spec.get("rate_mbit")
    cmds = [["tc", "qdisc", "del", "dev", dev, "root"]]  # may fail if absent; caller ignores
    if netem:
        cmds.append(["tc", "qdisc", "add", "dev", dev, "root", "handle", "1:", "netem", "limit", "10000", *netem])
        if rate:
            cmds.append(["tc", "qdisc", "add", "dev", dev, "parent", "1:1", "handle", "10:", "tbf",
                         "rate", f"{rate}mbit", "burst", TBF_BURST, "latency", TBF_LATENCY])
    elif rate:
        cmds.append(["tc", "qdisc", "add", "dev", dev, "root", "handle", "10:", "tbf",
                     "rate", f"{rate}mbit", "burst", TBF_BURST, "latency", TBF_LATENCY])
    return cmds


def setup_ifb_cmds() -> list[list[str]]:
    """One-time: redirect eth0 ingress to ifb0 so the downlink can be shaped."""
    return [
        ["ip", "link", "add", "ifb0", "type", "ifb"],
        ["ip", "link", "set", "ifb0", "up"],
        ["tc", "qdisc", "add", "dev", "eth0", "handle", "ffff:", "ingress"],
        ["tc", "filter", "add", "dev", "eth0", "parent", "ffff:", "protocol", "all", "u32",
         "match", "u32", "0", "0", "action", "mirred", "egress", "redirect", "dev", "ifb0"],
    ]


def link_cmds(up: dict | None, down: dict | None) -> list[list[str]]:
    """Commands that (re)apply a link. Safe to call repeatedly (timeline changes)."""
    return _qdisc_cmds("eth0", up or {}) + _qdisc_cmds("ifb0", down or {})


def expected_rtt_ms(up: dict | None, down: dict | None) -> float:
    return float((up or {}).get("delay_ms", 0) + (down or {}).get("delay_ms", 0))


def describe(up: dict | None, down: dict | None) -> str:
    def one(s):
        if not s:
            return "none"
        parts = []
        if s.get("delay_ms"):
            parts.append(f"{s['delay_ms']}ms" + (f"±{s['jitter_ms']}" if s.get("jitter_ms") else ""))
        if s.get("loss_pct"):
            parts.append(f"loss {s['loss_pct']}%")
        if s.get("rate_mbit"):
            parts.append(f"{s['rate_mbit']}Mbit")
        return " ".join(parts) or "none"
    return f"up[{one(up)}] down[{one(down)}]"
