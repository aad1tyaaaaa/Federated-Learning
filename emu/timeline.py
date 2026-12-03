"""Timeline scheduler: link changes and availability events fixed in wall-clock time.

Times are seconds after the orchestrator's start signal (the moment training is allowed
to start). The same expanded timeline is replayed for every arm of a comparison (rule 2).

Sources (all optional, combined), from the run config's [timeline] table or a network preset:
  events  explicit list:
            {t, cid, action="link", up={...}, down={...}}     set the link (full spec)
            {t, cid, action="sleep",     duration_s}           docker pause ... unpause
            {t, cid, action="blackhole", duration_s}           100 % loss both directions
            {t, cid, action="crash",     down_s}               docker kill ... docker start
  trace   CSV file: t_s,cid,dir,delay_ms,jitter_ms,loss_pct,rate_mbit   (dir = up|down|both;
          empty cell = unset). Each row replaces that direction's link.
  gilbert_elliott   list of {cids, step_s, p_gb, p_bg, good={...}, bad={...}}: a two-state
          Markov chain per client, stepped every step_s seconds with a seeded RNG. good/bad
          are overrides merged onto the client's base link; `rate_factor` scales its rate.

expand() turns all of this into an explicit, sorted list of primitive events BEFORE the run
(link / pause / unpause / blackhole_on / blackhole_off / kill / start), with full link specs,
and the orchestrator saves it as timeline.json. Same inputs + same seed -> identical list.

Stated tolerance (orchestrator): an event is on time if its command has finished within
1 s of the planned time, 2 s for `start` (a container restart alone takes ~1 s).

Runner applies the list on time (one thread per client) and logs, for every event: planned t, applied t (start and
end of the command), lag, the commands' result, and for link changes the `tc` readback of
both devices and whether it matches the intended spec. A container that is paused or
killed cannot be configured, so link changes for it are remembered and applied as soon as
it runs again (logged as deferred).
"""
from __future__ import annotations

import copy
import csv
import hashlib
import json
import random
import threading
import time
from typing import Callable, Optional

from . import links

AVAILABILITY = {"sleep": ("pause", "unpause"), "blackhole": ("blackhole_on", "blackhole_off"),
                "crash": ("kill", "start")}
ORDER = {"start": 0, "unpause": 0, "blackhole_off": 1, "link": 2, "blackhole_on": 3, "pause": 4, "kill": 4}


def _merge(base: Optional[dict], over: dict) -> dict:
    out = dict(base or {})
    for k, v in over.items():
        if k == "rate_factor":
            continue
        out[k] = v
    if "rate_factor" in over and out.get("rate_mbit"):
        out["rate_mbit"] = round(out["rate_mbit"] * float(over["rate_factor"]), 3)
    return out


def _read_trace(path: str) -> list[dict]:
    rows: dict = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            t, cid = float(r["t_s"]), int(r["cid"])
            spec = {k: float(r[k]) for k in ("delay_ms", "jitter_ms", "loss_pct", "rate_mbit")
                    if r.get(k) not in (None, "")}
            ev = rows.setdefault((t, cid), {"t": t, "cid": cid, "kind": "link", "source": "trace"})
            for d in (("up", "down") if r["dir"] == "both" else (r["dir"],)):
                ev[d] = spec
    return list(rows.values())


def gilbert_elliott(cid: int, base_up: dict, base_down: dict, ge: dict, seed: int, duration_s: float,
                    index: int = 0) -> tuple[list[dict], list[int]]:
    """Events for one client and its 0/1 (good/bad) state per step. The RNG is seeded by
    (seed, cid, index) only, so a client's chain does not depend on other clients."""
    rng = random.Random(f"ge:{seed}:{cid}:{index}")
    step, p_gb, p_bg = float(ge["step_s"]), float(ge["p_gb"]), float(ge["p_bg"])
    spec = {0: ge.get("good", {}), 1: ge.get("bad", {})}
    state, states, events = 0, [], []
    k = 0
    while k * step < duration_s:
        if k > 0:
            u = rng.random()
            state = (1 if u < p_gb else 0) if state == 0 else (0 if u < p_bg else 1)
        if k == 0 or state != states[-1]:
            events.append({"t": round(k * step, 3), "cid": cid, "kind": "link", "source": "ge",
                           "ge_state": "bad" if state else "good",
                           "up": _merge(base_up, spec[state]), "down": _merge(base_down, spec[state])})
        states.append(state)
        k += 1
    return events, states


def expand(tl: dict, base_links: dict[int, tuple[dict, dict]], seed: int, duration_s: float) -> dict:
    """Explicit event list. base_links: cid -> (up, down) at t=0."""
    events: list[dict] = []
    ge_states: dict = {}
    for i, ge in enumerate(tl.get("gilbert_elliott", [])):
        for cid in ge.get("cids", sorted(base_links)):
            up, down = base_links[cid]
            evs, states = gilbert_elliott(cid, up, down, ge, seed, duration_s, i)
            events += evs
            ge_states[str(cid)] = {"step_s": ge["step_s"], "states": "".join(map(str, states)),
                                   "bad_fraction": round(sum(states) / max(len(states), 1), 3)}
    if tl.get("trace"):
        events += _read_trace(tl["trace"])
    for e in tl.get("events", []):
        cid, t, act = int(e["cid"]), float(e["t"]), e["action"]
        if act == "link":
            up, down = base_links.get(cid, ({}, {}))
            events.append({"t": t, "cid": cid, "kind": "link", "source": "explicit",
                           "up": e.get("up", up), "down": e.get("down", down)})
        elif act in AVAILABILITY:
            dur = float(e.get("duration_s", e.get("down_s", 0)))
            if dur <= 0:
                raise ValueError(f"{act} at t={t} for c{cid} needs duration_s/down_s > 0")
            on, off = AVAILABILITY[act]
            events.append({"t": t, "cid": cid, "kind": on, "source": "explicit", "duration_s": dur})
            events.append({"t": round(t + dur, 3), "cid": cid, "kind": off, "source": "explicit"})
        else:
            raise ValueError(f"unknown timeline action {act!r}")
    events = [e for e in events if e["t"] < duration_s or e["kind"] in ("unpause", "blackhole_off", "start")]
    events.sort(key=lambda e: (e["t"], e["cid"], ORDER[e["kind"]]))
    _check_availability(events)
    for i, e in enumerate(events):
        e["id"] = i
    body = json.dumps(events, sort_keys=True)
    return {"seed": seed, "duration_s": duration_s, "events": events, "ge_states": ge_states,
            "sha256": hashlib.sha256(body.encode()).hexdigest()[:16]}


def _check_availability(events: list[dict]) -> None:
    """Outages of one client must not overlap (a paused container cannot be killed, etc.)."""
    down: dict[int, str] = {}
    for e in events:
        k, c = e["kind"], e["cid"]
        if k in ("pause", "blackhole_on", "kill"):
            if c in down:
                raise ValueError(f"t={e['t']}: c{c} {k} overlaps its {down[c]}")
            down[c] = k
        elif k in ("unpause", "blackhole_off", "start"):
            down.pop(c, None)


# ---- execution ------------------------------------------------------------------------------
class DockerBackend:
    """Applies primitive events to containers (host side, via the docker CLI).

    `netctl` maps a client container to a sidecar that shares its network namespace
    (`--network container:<client>`, own unthrottled cgroup). tc runs there, so applying a
    link change does not wait on the client's CPU quota (Phase 2 harsh run: `docker exec`
    into a 0.13-core client lagged up to 3.8 s). A started (crashed) client gets a fresh
    netns, so its sidecar is restarted right after it to join the new one.
    """

    def __init__(self, sh: Callable, netctl: Optional[dict[str, str]] = None):
        self.sh = sh
        self.netctl = netctl or {}

    def tc(self, container: str, cmds) -> tuple[bool, str, dict]:
        """Apply and read back in ONE docker exec (keeps the apply latency low)."""
        script = links.as_script(cmds) + "\n" + "\n".join(
            f"echo '#{dev}'; tc -j qdisc show dev {dev}" for dev in links.DEVS)
        target = self.netctl.get(container, container)
        r = self.sh(["docker", "exec", target, "sh", "-c", script], check=False, timeout=30)
        rb, dev = {}, None
        for line in (r.stdout or "").splitlines():
            if line.startswith("#"):
                dev = line[1:]
            elif dev:
                try:
                    rb[dev] = links.parse_readback(line)
                except ValueError:
                    pass
        return r.returncode == 0, (r.stderr or "").strip()[-300:], rb

    def docker(self, verb: str, container: str) -> tuple[bool, str]:
        r = self.sh(["docker", verb, container], check=False, timeout=60)
        ok, err = r.returncode == 0, (r.stderr or "").strip()[-300:]
        if ok and verb == "start" and container in self.netctl:
            r = self.sh(["docker", "restart", "-t", "0", self.netctl[container]], check=False, timeout=60)
            ok, err = r.returncode == 0, (r.stderr or "").strip()[-300:]
        return ok, err


class Runner(threading.Thread):
    """Replays an expanded timeline against a backend, relative to t0 (time.monotonic())."""

    def __init__(self, timeline: dict, containers: dict[int, str], base_links: dict[int, tuple[dict, dict]],
                 backend, t0: float, log_path: Optional[str] = None, on_log: Optional[Callable] = None):
        super().__init__(daemon=True)
        self.events = timeline["events"]
        self.containers = containers
        self.backend = backend
        self.t0 = t0
        self.stop_flag = threading.Event()
        self.lock = threading.Lock()
        self.records: list[dict] = []
        self.log_path, self.on_log = log_path, on_log
        self.state = {cid: {"up": copy.deepcopy(u), "down": copy.deepcopy(d), "blackhole": False,
                            "paused": False, "killed": False, "dirty": False}
                      for cid, (u, d) in base_links.items()}

    def now(self) -> float:
        return time.monotonic() - self.t0

    def effective(self, cid: int) -> tuple[dict, dict]:
        s = self.state[cid]
        return (links.BLACKHOLE, links.BLACKHOLE) if s["blackhole"] else (s["up"], s["down"])

    def _apply_link(self, cid: int, rec: dict, setup: bool = False) -> None:
        c = self.containers[cid]
        up, down = self.effective(cid)
        cmds = (links.setup_ifb_cmds() if setup else []) + links.link_cmds(up, down)
        ok, err, rb = self.backend.tc(c, cmds)
        rec.update(ok=ok and rec.get("ok", True), error=err or rec.get("error"), readback=rb,
                   intended={"up": up, "down": down},
                   readback_ok=bool(rb.get("eth0") and rb.get("ifb0")
                                    and links.readback_matches(up, rb["eth0"])
                                    and links.readback_matches(down, rb["ifb0"])))
        self.state[cid]["dirty"] = False

    def apply(self, e: dict) -> dict:
        cid, kind = e["cid"], e["kind"]
        s, c = self.state[cid], self.containers[cid]
        rec = {"id": e["id"], "cid": cid, "kind": kind, "source": e.get("source"),
               "t_planned": e["t"], "t_applied_start": round(self.now(), 4)}
        if kind == "link":
            s["up"], s["down"] = e["up"], e["down"]
            if e.get("ge_state"):
                rec["ge_state"] = e["ge_state"]
        elif kind == "blackhole_on":
            s["blackhole"] = True
        elif kind == "blackhole_off":
            s["blackhole"] = False
        if kind in ("link", "blackhole_on", "blackhole_off"):
            if s["paused"] or s["killed"]:
                s["dirty"] = True
                rec["deferred"] = "paused" if s["paused"] else "killed"
            else:
                self._apply_link(cid, rec)
        elif kind in ("pause", "unpause", "kill", "start"):
            ok, err = self.backend.docker(kind, c)
            rec.update(ok=ok, error=err or None)
            if kind == "pause":
                s["paused"] = True
            elif kind == "kill":
                s["killed"] = True
            elif kind == "unpause":
                s["paused"] = False
                if s["dirty"]:
                    self._apply_link(cid, rec)
            elif kind == "start":
                s["killed"] = False
                self._apply_link(cid, rec, setup=True)  # a restarted container has a fresh netns
        rec["t_applied_end"] = round(self.now(), 4)
        rec["lag_s"] = round(rec["t_applied_end"] - e["t"], 4)
        return rec

    def _log(self, rec: dict) -> None:
        with self.lock:
            self.records.append(rec)
            if self.log_path:
                with open(self.log_path, "a") as f:
                    f.write(json.dumps(rec) + "\n")
        if self.on_log:
            self.on_log(rec)

    def _run_client(self, events: list[dict]) -> None:
        for e in events:
            while not self.stop_flag.is_set():
                wait = e["t"] - self.now()
                if wait <= 0:
                    break
                self.stop_flag.wait(min(wait, 0.5))
            if self.stop_flag.is_set():
                self._log({"id": e["id"], "cid": e["cid"], "kind": e["kind"], "t_planned": e["t"],
                           "skipped": "run ended"})
                continue
            try:
                self._log(self.apply(e))
            except Exception as ex:  # keep going: one failed event must not stop the timeline
                self._log({"id": e["id"], "cid": e["cid"], "kind": e["kind"], "t_planned": e["t"],
                           "ok": False, "error": f"{type(ex).__name__}: {ex}"})

    def run(self) -> None:
        """One thread per client: events of different clients at the same time don't queue
        behind each other; a client's own events stay in order."""
        by_cid: dict[int, list] = {}
        for e in self.events:
            by_cid.setdefault(e["cid"], []).append(e)
        threads = [threading.Thread(target=self._run_client, args=(evs,), daemon=True) for evs in by_cid.values()]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

    def stop(self) -> None:
        self.stop_flag.set()

    def summary(self, tolerance_s) -> dict:
        """tolerance_s: seconds, or {kind: seconds, "default": seconds}."""
        tol = tolerance_s if isinstance(tolerance_s, dict) else {"default": tolerance_s}
        lim = lambda r: tol.get(r["kind"], tol["default"])
        applied = [r for r in self.records if "t_applied_end" in r]
        lags = sorted(r["lag_s"] for r in applied)
        bad_rb = [r["id"] for r in applied if "readback_ok" in r and not r["readback_ok"]]
        return {"planned": len(self.events), "applied": len(applied),
                "skipped": sum(1 for r in self.records if r.get("skipped")),
                "failed": [r["id"] for r in self.records if r.get("ok") is False],
                "deferred": [r["id"] for r in applied if r.get("deferred")],
                "lag_s": {"median": lags[len(lags) // 2], "max": lags[-1]} if lags else None,
                "tolerance_s": tolerance_s,
                "late": [r["id"] for r in applied if r["lag_s"] > lim(r)],
                "readback_mismatch": bad_rb}
