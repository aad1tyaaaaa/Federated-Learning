"""Link emulation inside a client container's network namespace (never on host interfaces).

A link has an uplink (client -> server) and a downlink (server -> client) spec:
    {"delay_ms": 50, "jitter_ms": 5, "loss_pct": 1.0, "rate_mbit": 10, "seed": 7}
Any field may be missing. The uplink is shaped on eth0 egress. The downlink is shaped on
ifb0, which receives eth0's ingress through a u32 redirect.

Structure per device, fixed for the whole run so changes never pass through an unshaped
state: root netem (handle 1:, always present, possibly with no impairment) and, when a
rate is set, a tbf child (handle 10:, parent 1:1). Changes use `tc qdisc replace`, which
rewrites every netem parameter (unspecified ones reset to 0) and keeps the tbf child.
`seed` fixes netem's loss/jitter PRNG, so paired runs draw the same random sequence.

Note: netem jitter reorders packets (each packet gets its own delay), which TCP sees as
loss signals. This is netem's documented behaviour and part of what "jitter" costs here.
"""
from __future__ import annotations

import json

TBF_LATENCY = "400ms"
BLACKHOLE = {"loss_pct": 100.0}  # both directions: nothing gets through, nothing errors
DEVS = ("eth0", "ifb0")          # up, down


def tbf_burst_bytes(rate_mbit: float) -> int:
    """tbf needs burst >= rate / HZ; 25 ms of traffic, at least 32 KiB.

    The bucket must cover one timer tick's worth of traffic. Under a hypervisor the
    guest's timers are coarser than on bare metal, so a bucket sized for bare-metal HZ
    underfills and the link settles well below its configured rate. Measured on the
    Multipass/QEMU target (Phase 6A), configured vs achieved with iperf3:

        burst      2 Mbit   5 Mbit   10 Mbit   50 Mbit
         4096 B      95 %     94 %      62 %      19 %
         6250 B      92 %     93 %      90 %      29 %
        32768 B      94 %     95 %      96 %      95 %

    Low rates were never affected (their rate/HZ is small); the error grows with the
    rate, which is the signature of the tick bound. 25 ms / 32 KiB keeps every rate we
    use within the Phase 0 tolerance on both the VM and bare metal. A larger bucket only
    lets the first burst through sooner; tbf still enforces the long-run rate, and at
    our transfer sizes (6.65 MB models) 32 KiB is under 0.5 % of a transfer.
    """
    return max(32768, int(rate_mbit * 1e6 / 8 * 0.025))


def netem_args(spec: dict) -> list[str]:
    a = []
    if spec.get("delay_ms"):
        a += ["delay", f"{spec['delay_ms']}ms"]
        if spec.get("jitter_ms"):
            a += [f"{spec['jitter_ms']}ms", "distribution", "normal"]
    if spec.get("loss_pct"):
        a += ["loss", f"{spec['loss_pct']}%"]
    if spec.get("seed") is not None:
        a += ["seed", str(int(spec["seed"]))]
    return a


def dev_cmds(dev: str, spec: dict | None) -> list[tuple[list[str], bool]]:
    """(command, may_fail) pairs that set one device to `spec`."""
    spec = spec or {}
    cmds = [(["tc", "qdisc", "replace", "dev", dev, "root", "handle", "1:", "netem", "limit", "10000",
              *netem_args(spec)], False)]
    rate = spec.get("rate_mbit")
    if rate:
        cmds.append((["tc", "qdisc", "replace", "dev", dev, "parent", "1:1", "handle", "10:", "tbf",
                      "rate", f"{rate}mbit", "burst", str(tbf_burst_bytes(rate)), "latency", TBF_LATENCY], False))
    else:
        cmds.append((["tc", "qdisc", "del", "dev", dev, "parent", "1:1", "handle", "10:"], True))
    return cmds


def link_cmds(up: dict | None, down: dict | None) -> list[tuple[list[str], bool]]:
    """Commands that (re)apply a link. Safe to call repeatedly (timeline changes)."""
    return dev_cmds("eth0", up) + dev_cmds("ifb0", down)


def setup_ifb_cmds() -> list[tuple[list[str], bool]]:
    """Once per container start: redirect eth0 ingress to ifb0 so the downlink can be shaped."""
    return [
        (["ip", "link", "add", "ifb0", "type", "ifb"], False),
        (["ip", "link", "set", "ifb0", "up"], False),
        (["tc", "qdisc", "add", "dev", "eth0", "handle", "ffff:", "ingress"], False),
        (["tc", "filter", "add", "dev", "eth0", "parent", "ffff:", "protocol", "all", "u32",
          "match", "u32", "0", "0", "action", "mirred", "egress", "redirect", "dev", "ifb0"], False),
    ]


def as_script(cmds: list[tuple[list[str], bool]]) -> str:
    """One shell script for a single `docker exec` (one exec per change keeps latency low)."""
    lines = ["set -e"]
    for cmd, may_fail in cmds:
        lines.append(" ".join(cmd) + (" 2>/dev/null || true" if may_fail else ""))
    return "\n".join(lines)


def parse_readback(tc_json: str) -> dict:
    """`tc -j qdisc show dev X` -> {"delay_ms", "jitter_ms", "loss_pct", "rate_mbit"}."""
    out = {"delay_ms": 0.0, "jitter_ms": 0.0, "loss_pct": 0.0, "rate_mbit": None}
    for q in json.loads(tc_json or "[]"):
        o = q.get("options", {})
        if q.get("kind") == "netem":
            d = o.get("delay") or {}
            out["delay_ms"] = round(d.get("delay", 0) * 1e3, 3)
            out["jitter_ms"] = round(d.get("jitter", 0) * 1e3, 3)
            out["loss_pct"] = round((o.get("loss-random") or {}).get("loss", 0) * 100, 4)
        elif q.get("kind") == "tbf":
            out["rate_mbit"] = round(o.get("rate", 0) * 8 / 1e6, 3)
    return out


def readback_matches(spec: dict | None, rb: dict) -> bool:
    spec = spec or {}
    ok = (abs(rb["delay_ms"] - float(spec.get("delay_ms") or 0)) < 0.01
          and abs(rb["jitter_ms"] - float(spec.get("jitter_ms") or 0)) < 0.01
          and abs(rb["loss_pct"] - float(spec.get("loss_pct") or 0)) < 1e-3)
    rate = spec.get("rate_mbit")
    return ok and (rb["rate_mbit"] is None if not rate else abs(rb["rate_mbit"] - rate) < 0.01 * rate)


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
