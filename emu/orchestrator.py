"""Run one FL experiment on the emulated testbed (host side, stdlib only).

  python3 -m emu.orchestrator configs/<file>.toml [--seed N] [--accept-warnings]

Steps: host profile + placement -> calibration lookup -> data shards (+ validation split)
-> bridge network -> server + client containers -> link shaping inside each client ->
verification (ping/iperf3 at full CPU, then CPU quotas + cgroup readback) -> expanded
timeline saved -> start gate + timeline runner -> wait -> logs, manifest, plot, report ->
cleanup. Every run writes results/<run_id>/ with the resolved config, git commit, host
profile, calibration, verified manifest, timeline (planned and applied), events, eval curve,
summary and a short report.md.

A run is one scenario (network, system, data presets; see emu/presets.py) + method + seed:

  [scenario]
  network = "stable"        # stable | moderate | harsh
  system  = "mild"          # homogeneous | mild | severe (target slowdowns 1:1:1:1, 1:1:2:4, 1:2:4:8)
  alpha   = 0.5             # Dirichlet alpha: 100 | 0.5 | 0.1

Hardware is never hard-coded. Cpusets come from emu/host_profile.placement(); quotas come
from calibration/<fingerprint>.json for the system preset. A run without a matching
calibration refuses to start unless the config says `smoke = true`; it then uses `speed`
directly as the quota and is labelled SMOKE everywhere.
"""
from __future__ import annotations

import argparse
import copy
import math
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import time
import tomllib

from . import calibrate, host_profile, hostload, links, presets, runlength, timeline

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# stated tolerance: an event is on time if its command finished within 1 s of the planned
# time (2 s for `start`: restarting a container alone takes ~1 s, measured 1.03 s)
EVENT_TOLERANCE_S = {"default": 1.0, "start": 2.0}


class OrchestratorError(Exception):
    pass


# Asynchronous methods (no rounds): eval every >= 10 s of wall clock by default (planner,
# Phase 4), so methods are compared at matched wall-clock times. Kept as names here so the
# orchestrator does not import the engine (host needs only Python 3).
ASYNC_METHODS = {"fedasync", "fedbuff", "fedat"}
T_LIM_FACTOR = 1.25   # SAFA's T_lim = 1.25 x slowest predicted healthy task (fl/strategies/safa.py)


def sh(cmd: list[str], check=True, timeout=None) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise OrchestratorError(f"{' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
    return r


def dexec(container: str, cmd: list[str], check=True, timeout=60) -> str:
    return sh(["docker", "exec", container, *cmd], check=check, timeout=timeout).stdout


def git_info() -> dict:
    def g(*a):
        return sh(["git", "-C", REPO, *a], check=False).stdout.strip()
    # results/ is excluded: the run's own output directory would otherwise mark every run dirty.
    status = g("status", "--porcelain", "--", ".", ":(exclude)results")
    return {"commit": g("rev-parse", "HEAD"), "dirty": bool(status), "dirty_files": status.splitlines()[:50]}


def ping_stats(text: str) -> dict:
    out = {}
    m = re.search(r"(\d+) packets transmitted, (\d+) received", text)
    if m:
        out["sent"], out["received"] = int(m.group(1)), int(m.group(2))
        out["loss_pct"] = round(100 * (out["sent"] - out["received"]) / out["sent"], 2)
    m = re.search(r"= ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+) ms", text)
    if m:
        out.update(rtt_min_ms=float(m.group(1)), rtt_avg_ms=float(m.group(2)),
                   rtt_max_ms=float(m.group(3)), rtt_mdev_ms=float(m.group(4)))
    return out


def netem_seed(seed: int, cid: int, direction: str) -> int:
    """Seed for netem's loss/jitter PRNG: identical across paired arms (same run seed)."""
    return int.from_bytes(hashlib.sha256(f"netem:{seed}:{cid}:{direction}".encode()).digest()[:4], "big")


def seeded(spec: dict | None, seed: int) -> dict:
    spec = dict(spec or {})
    if spec.get("loss_pct") or spec.get("jitter_ms"):
        spec["seed"] = seed
    return spec


def model_bytes(model: str) -> int:
    if model != "mcmahan_cnn":
        raise OrchestratorError(f"unknown model size for {model}")
    return 6_653_480  # McMahan CNN, 1,663,370 fp32 parameters (fl/models.py)


class Run:
    def __init__(self, cfg: dict, args):
        self.cfg, self.args = cfg, args
        self.seed = int(args.seed if args.seed is not None else cfg.get("seed", 0))
        self.data_seed = int(cfg.get("data_seed", self.seed))
        self.name = cfg["name"]
        self.smoke = bool(cfg.get("smoke", False))
        self.scenario = cfg.get("scenario")
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        tag = ""
        if self.scenario:
            sc = self.scenario
            tag = f"_{sc['network']}-{sc['system']}-a{presets.alpha(sc['alpha']):g}"
        # label: SMOKE (uncalibrated), TUNING / DEV (dev-laptop selection and comparison, not
        # for the report), or "calibrated" (default). Non-default labels end the run id.
        self.label = "SMOKE" if self.smoke else str(cfg.get("label", "calibrated"))
        self.run_id = f"{stamp}_{self.name}{tag}_s{self.seed}" + ("" if self.label == "calibrated" else f"_{self.label}")
        self.out = os.path.join(REPO, "results", self.run_id)
        self.tag = f"fl6g-{stamp[-6:]}"
        self.net = f"{self.tag}-net"
        self.server = f"{self.tag}-server"
        self.image = cfg.get("image", "fl6g-torch:p1")
        self.clients_cfg = self.resolve_clients()
        self.n = len(self.clients_cfg)
        self.manifest: dict = {"run_id": self.run_id, "label": self.label,
                               "seed": self.seed, "data_seed": self.data_seed, "scenario": self.scenario,
                               "warnings": []}
        self.containers: list[str] = []
        self.netctl: dict[str, str] = {}  # client container -> tc sidecar
        self.runner = None

    # ---- configuration --------------------------------------------------------------------------
    def resolve_clients(self) -> list[dict]:
        """Client rows from the scenario presets (or explicit [[clients]] without a scenario)."""
        defaults = self.cfg.get("client_defaults", {})
        if not self.scenario:
            return [dict(defaults, **c) for c in self.cfg["clients"]]
        if self.cfg.get("clients"):
            raise OrchestratorError("use either [scenario] or [[clients]], not both")
        n = int(self.scenario.get("clients", 4))
        base, _ = presets.network(self.scenario["network"], n)
        slows = presets.system(self.scenario["system"], n)
        return [dict(defaults, slowdown=s, speed=1.0 / s, up=up, down=down)
                for s, (up, down) in zip(slows, base)]

    def alpha(self) -> float:
        if self.scenario:
            return presets.alpha(self.scenario["alpha"])
        return float(self.cfg.get("data", {}).get("alpha", 0.5))

    def log(self, msg):
        print(f"[{dt.datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

    # ---- preparation ------------------------------------------------------------------------
    def prepare(self):
        os.makedirs(os.path.join(self.out, "control"), exist_ok=True)
        os.makedirs(os.path.join(self.out, "logs"), exist_ok=True)
        shutil.copy(self.args.config, os.path.join(self.out, "config.toml"))
        self.write("config_resolved.json", self.cfg)  # after batch overrides (emu/batch.py)
        self.manifest["git"] = git_info()
        prof = host_profile.profile()
        placement = host_profile.placement(prof["topology"], self.n)
        prof["placement"] = placement
        self.write("host_profile.json", prof)
        self.placement = placement
        self.manifest["placement"] = placement
        if placement["warnings"] and not self.args.accept_warnings:
            raise OrchestratorError("placement warnings (re-run with --accept-warnings to proceed):\n  "
                                    + "\n  ".join(placement["warnings"]))
        self.manifest["warnings"] += placement["warnings"]
        cf = prof["cpufreq"]
        self.manifest["cpufreq"] = cf
        if cf.get("power_profile") not in (None, "performance") or cf.get("epp") in ("power", "balance_power"):
            self.manifest["warnings"].append(
                f"CPU power profile {cf.get('power_profile')}/epp {cf.get('epp')}: not a fixed-frequency "
                "setup (see docs/TARGET_HOST.md); results are only comparable to runs with the same profile")
        image_id = sh(["docker", "image", "inspect", "-f", "{{.Id}}", self.image]).stdout.strip()
        self.manifest["image"] = {"name": self.image, "id": image_id}
        c = self.cfg["strategy"].get("client", {})
        ident = calibrate.identity(prof, image_id, placement["clients_cpuset"], self.cfg.get("model", "mcmahan_cnn"),
                                   int(c.get("batch_size", 32)), int(self.clients_cfg[0].get("threads", 1)),
                                   (self.cfg.get("calibration") or {}).get("duty"))
        fp = calibrate.fingerprint(ident)
        cal = calibrate.load(fp)
        self.calibration = None
        if cal is None:
            msg = (f"no calibration for this host/power profile/image/workload (fingerprint {fp}); "
                   f"run: python3 -m emu.calibrate --accept-warnings")
            if not self.smoke:
                raise OrchestratorError(msg + "\n  (or set smoke = true for an uncalibrated SMOKE run)")
            self.manifest["warnings"].append("SMOKE run: " + msg)
            self.manifest["calibration"] = {"fingerprint": fp, "found": False}
        else:
            shutil.copy(calibrate.cal_path(fp), os.path.join(self.out, "calibration.json"))
            self.calibration = cal
            self.manifest["calibration"] = {"fingerprint": fp, "found": True, "created": cal["created"],
                                            "file": os.path.relpath(calibrate.cal_path(fp), REPO),
                                            "t_ref_ms": cal["t_ref_ms"]}
        self.resolve_quotas()
        self.resolve_budget()

    def resolve_quotas(self):
        sysname = (self.scenario or {}).get("system")
        cal = self.calibration
        if cal is not None and sysname:
            p = cal["presets"].get(sysname)
            if p is None:
                raise OrchestratorError(f"calibration has no preset {sysname!r}")
            if not p["ok"]:
                self.manifest["warnings"].append(f"calibration preset {sysname} outside tolerance: {p['error_pct']} %")
            for c, q, t, e in zip(self.clients_cfg, p["quotas"], p["step_ms"], p["error_pct"]):
                c["cpus"], c["cpus_source"], c["step_ms"] = float(q), f"calibration:{sysname}", float(t)
                c["calib_error_pct"] = e
            self.manifest["calibration"].update(preset=sysname, tolerance=cal["params"]["tolerance"], quotas=p["quotas"], step_ms=p["step_ms"],
                                                achieved=p["achieved"], error_pct=p["error_pct"])
        else:
            if not self.smoke and cal is None:
                raise OrchestratorError("non-smoke runs need a calibration")
            if cal is not None and not sysname:
                raise OrchestratorError("calibrated runs need [scenario] system = ... to pick quotas")
            for c in self.clients_cfg:
                q = c.get("cpus", c.get("speed"))
                if q is None:
                    raise OrchestratorError("client needs `cpus` or `speed`")
                c["cpus"], c["cpus_source"] = float(q), "speed (uncalibrated, SMOKE)"

    def resolve_budget(self):
        """Host-agnostic budgets (Phase 5, final plan): [server] budget_rounds = N sets
        max_wall_s = time_budget_s = N x the predicted healthy FedAvg round of a reference
        scenario (budget_ref = {system, network, local_steps}; default: this run's scenario
        and K), rounded up to 10 s, at least budget_min_s (e.g. so the harsh preset's
        fixed-time outages fall inside the run). Every arm of a block uses the same reference,
        so compared arms get the same budget on a host; on a faster host the budget shrinks
        with the rounds it takes. Model bytes are the plain model's for every method."""
        s = self.cfg.setdefault("server", {})
        if not s.get("budget_rounds"):
            return
        if self.calibration is None:
            raise OrchestratorError("budget_rounds needs a calibration (no budget for SMOKE runs)")
        bud = runlength.budget(self.cfg, self.calibration)
        s["max_wall_s"] = s["time_budget_s"] = bud["budget_s"]
        self.manifest["budget"] = bud

    def shards(self) -> dict:
        d = self.cfg.get("data", {})
        alpha, n = self.alpha(), self.n
        val_size, split_seed = int(d.get("val_size", 5000)), int(d.get("split_seed", 0))
        root = os.path.join(REPO, "data", "shards")
        if val_size:
            rel = f"fmnist_K{n}_a{alpha:g}_d{self.data_seed}_val{val_size}s{split_seed}"
        else:
            rel = f"fmnist_K{n}_a{alpha:g}_s{self.data_seed}"
        if not os.path.exists(os.path.join(root, rel, "partition.json")):
            self.log(f"making shards {rel}")
            sh(["docker", "run", "--rm", "-v", f"{REPO}:/app:ro", "-v", f"{REPO}/data:/data", "-w", "/app",
                self.image, "python", "-m", "fl.data", "make-shards", "--clients", str(n),
                "--alpha", str(alpha), "--data-seed", str(self.data_seed), "--val-size", str(val_size),
                "--split-seed", str(split_seed)])
        with open(os.path.join(root, rel, "partition.json")) as f:
            part = json.load(f)
        self.write("partition.json", part)
        self.manifest["data"] = {"alpha": alpha, "data_seed": self.data_seed, "val_size": val_size,
                                 "split_seed": split_seed, "shards": "data/shards/" + rel, "val": part.get("val")}
        return {"dir": "/data/shards/" + rel,
                "val_path": "/data/" + part["val"]["path"] if part.get("val") else None}

    def server_config(self, data: dict) -> dict:
        s = self.cfg.get("server", {})
        strat = copy.deepcopy(self.cfg["strategy"])
        eval_set = s.get("eval_set", "val")
        if eval_set == "val" and not data["val_path"]:
            raise OrchestratorError("eval_set = 'val' needs data.val_size > 0")
        if strat.get("round_timeout_s") == "auto":
            strat["round_timeout_s"] = self.auto_timeout(strat)
        if strat.get("name") == "scaffold":
            strat.setdefault("num_clients", self.n)
        if strat.get("name") == "safa" and strat.get("t_lim_s", "auto") == "auto":
            strat["t_lim_s"] = self.auto_t_lim(strat)
        if strat.get("name") == "add":
            self.auto_add(strat)
        self.manifest["eval_set"] = eval_set
        self.manifest["round_timeout_s"] = strat.get("round_timeout_s")
        if strat.get("name") == "safa":
            self.manifest["t_lim_s"] = strat.get("t_lim_s")
        return {"run_id": self.run_id, "seed": self.seed, "model": self.cfg.get("model", "mcmahan_cnn"),
                "listen": f"0.0.0.0:{s.get('port', 7000)}", "min_clients": self.n,
                "start_file": "/out/control/start", "max_wall_s": s.get("max_wall_s", 3600),
                "out_dir": "/out", "strategy": strat, "eval_set": eval_set,
                "eval_every_versions": s.get("eval_every_versions", 1),
                "eval_min_interval_s": s.get("eval_min_interval_s",
                                             10 if strat.get("name") in ASYNC_METHODS else 0),
                "hb_interval_s": s.get("hb_interval_s", 2.0), "hb_timeout_s": s.get("hb_timeout_s", 20.0),
                "time_budget_s": s.get("time_budget_s", s.get("max_wall_s", 3600)),
                "target_accuracy": s.get("target_accuracy"),
                "target_slowdown": {str(i): c.get("slowdown") for i, c in enumerate(self.clients_cfg)
                                    if c.get("slowdown") is not None},
                "eval": {"raw_dir": "/data/fashion-mnist", "val_path": data["val_path"],
                         "samples": s.get("eval_samples"), "threads": s.get("threads", 2)}}

    def predicted_round(self, strat: dict) -> dict | None:
        steps = [c.get("step_ms") for c in self.clients_cfg]
        if None in steps:
            return None
        K = int(strat.get("client", {}).get("local_steps", 50))
        # SCAFFOLD sends c with every task and dc with every update: twice the model bytes
        factor = 2 if strat.get("name") == "scaffold" else 1
        return runlength.predict_round(steps, K, factor * model_bytes(self.cfg.get("model", "mcmahan_cnn")),
                                       [(c.get("up"), c.get("down")) for c in self.clients_cfg])

    def auto_timeout(self, strat: dict) -> float:
        """Planner default: 3x the healthy round time predicted from the calibration."""
        pred = self.predicted_round(strat)
        if pred is None:
            fallback = float(self.cfg.get("server", {}).get("smoke_round_timeout_s", 300))
            self.manifest["warnings"].append(f"round_timeout_s=auto without calibration: using {fallback} s")
            return fallback
        self.manifest["predicted_round"] = pred
        return round(3 * pred["round_s"], 1)

    def auto_t_lim(self, strat: dict) -> float:
        """SAFA's round time limit (fl/strategies/safa.py): 1.25x the predicted healthy task
        time of the slowest client, so an active client can finish within T_lim."""
        pred = self.predicted_round(strat)
        if pred is None:
            fallback = float(self.cfg.get("server", {}).get("smoke_round_timeout_s", 300))
            self.manifest["warnings"].append(f"t_lim_s=auto without calibration: using {fallback} s")
            return fallback
        self.manifest["predicted_round"] = pred
        return round(T_LIM_FACTOR * max(c["total_s"] for c in pred["clients"]), 1)

    def auto_add(self, strat: dict) -> None:
        """ADD (fl/strategies/add.py): prior T_i = predicted healthy task time per client;
        theta_t_s / epsilon_s from theta_rel / eps_rel x the fastest predicted time."""
        pred = self.predicted_round(strat)
        rel = {k: strat.pop(k) for k in ("theta_rel", "eps_rel") if k in strat}
        if pred is None:
            if strat.get("theta_t_s") in (None, "auto") or strat.get("epsilon_s") in (None, "auto"):
                raise OrchestratorError("add with theta_t_s/epsilon_s = auto needs a calibration")
            return
        self.manifest["predicted_round"] = pred
        times = [c["total_s"] for c in pred["clients"]]
        strat.setdefault("prior_times_s", times)
        strat.setdefault("prior_compute_s", [c["compute_s"] for c in pred["clients"]])
        t_fast = min(times)
        if strat.get("theta_t_s", "auto") == "auto":
            strat["theta_t_s"] = round(float(rel.get("theta_rel", 0.4)) * t_fast, 3)
        if strat.get("epsilon_s", "auto") == "auto":
            strat["epsilon_s"] = round(float(rel.get("eps_rel", 0.1)) * t_fast, 3)
        self.manifest["add"] = {"t_fast_s": t_fast, **rel, "theta_t_s": strat["theta_t_s"],
                                "epsilon_s": strat["epsilon_s"]}

    # ---- containers -------------------------------------------------------------------------
    def common(self, mem: str) -> list[str]:
        return ["--network", self.net, "--memory", mem, "--memory-swap", mem,
                "-v", f"{REPO}:/app:ro", "-v", f"{REPO}/data:/data:ro", "-w", "/app",
                "--label", f"fl6g.run={self.run_id}"]

    def start_containers(self, data: dict):
        sh(["docker", "network", "create", self.net])
        scfg = self.server_config(data)
        self.write("server_config.json", scfg)
        s = self.cfg.get("server", {})
        mem = s.get("memory", "1g")
        self.containers.append(self.server)
        sh(["docker", "run", "-d", "--name", self.server, *self.common(mem),
            "--cpuset-cpus", self.placement["server_cpuset"], "-v", f"{self.out}:/out",
            self.image, "python", "-m", "fl.server", "--config", "/out/server_config.json"])
        port = s.get("port", 7000)
        self.client_rows = []
        for i, c in enumerate(self.clients_cfg):
            name = f"{self.tag}-c{i}"
            mem = c.get("memory", "768m")
            cpuset = self.placement["clients_cpuset"][i]
            self.containers.append(name)
            # Start at a full core: link verification (iperf3) must not be CPU-bound. The
            # calibrated quota is applied (and read back) right after the link checks.
            sh(["docker", "run", "-d", "--name", name, *self.common(mem), "--cap-add", "NET_ADMIN",
                "--cpuset-cpus", cpuset, *calibrate.cpu_args(1.0),
                self.image, "python", "-m", "fl.client", "--server", f"{self.server}:{port}",
                "--cid", str(i), "--shard", f"{data['dir']}/client_{i}.npz",
                "--model", self.cfg.get("model", "mcmahan_cnn"), "--threads", str(c.get("threads", 1)),
                "--hb-interval", str(scfg["hb_interval_s"]), "--hb-timeout", str(scfg["hb_timeout_s"])])
            # tc sidecar: shares the client's netns, runs on the server's cores, never throttled
            self.netctl[name] = f"{name}-net"
            self.containers.insert(0, self.netctl[name])
            sh(["docker", "run", "-d", "--name", self.netctl[name], "--network", f"container:{name}",
                "--cap-add", "NET_ADMIN", "--memory", "64m", "--cpuset-cpus", self.placement["server_cpuset"],
                "--label", f"fl6g.run={self.run_id}", self.image, "sleep", "infinity"])
            up = seeded(c.get("up"), netem_seed(self.seed, i, "up"))
            down = seeded(c.get("down"), netem_seed(self.seed, i, "down"))
            self.client_rows.append({"cid": i, "container": name, "cpuset": cpuset, "cpus": c["cpus"],
                                     "cpus_source": c["cpus_source"], "slowdown": c.get("slowdown"),
                                     "step_ms_calibrated": c.get("step_ms"),
                                     "calib_error_pct": c.get("calib_error_pct"),
                                     "memory": mem, "up": up, "down": down, "link": links.describe(up, down)})
        if self.smoke:
            self.manifest["warnings"].append("SMOKE: CPU quotas taken from `speed` without calibration")

    def apply_links(self):
        backend = timeline.DockerBackend(sh, self.netctl)
        for r in self.client_rows:
            ok, err, rb = backend.tc(r["container"], links.setup_ifb_cmds() + links.link_cmds(r["up"], r["down"]))
            if not ok:
                raise OrchestratorError(f"{r['container']}: link setup failed: {err}")
            r["qdisc_readback"] = rb
            if not (links.readback_matches(r["up"], rb.get("eth0") or {}) and
                    links.readback_matches(r["down"], rb.get("ifb0") or {})):
                raise OrchestratorError(f"{r['container']}: tc readback {rb} != {r['up']}/{r['down']}")

    def verify(self):
        """Read back what was actually applied; fail the run if it doesn't match."""
        dexec(self.server, ["iperf3", "-s", "-D"])
        time.sleep(0.5)
        failures = []
        for r in self.client_rows:
            c = r["container"]
            r["ping"] = ping_stats(dexec(c, ["ping", "-q", "-c", "20", "-i", "0.1", self.server], check=False))
            exp = links.expected_rtt_ms(r["up"], r["down"])
            r["rtt_expected_ms"] = exp
            got = r["ping"].get("rtt_avg_ms")
            jit = (r["up"] or {}).get("jitter_ms", 0) + (r["down"] or {}).get("jitter_ms", 0)
            if got is None or abs(got - exp) > max(3.0, 0.1 * exp) + 1.0 + jit:
                failures.append(f"c{r['cid']} RTT {got} ms, expected ~{exp} ms")
            for direction, spec, flag in (("up", r["up"], []), ("down", r["down"], ["-R"])):
                rate = (spec or {}).get("rate_mbit")
                if not rate:
                    continue
                # Check: UDP offered at 2x the rate measures the rate limiter itself
                # (TCP under loss/RTT stays below the limit; measured 3.84 of 5 Mbit with
                # 1 % loss / 100 ms RTT). Expected receive rate = rate * (1 - loss).
                udp = self._iperf(c, ["-u", "-b", f"{2 * rate}M", *flag])
                loss = (spec or {}).get("loss_pct", 0) / 100
                expect = rate * (1 - loss)
                r[f"udp_{direction}_mbps"] = udp
                if udp is None or abs(udp - expect) > 0.15 * expect:
                    failures.append(f"c{r['cid']} {direction} UDP {udp} Mbit/s, expected ~{expect:.2f}")
                # Info only: what TCP (and hence model transfers) actually gets on this link.
                r[f"tcp_{direction}_mbps"] = self._iperf(c, flag)
            self.log(f"c{r['cid']} cpuset={r['cpuset']} {r['link']} rtt={got}ms "
                     f"udp up/down={r.get('udp_up_mbps')}/{r.get('udp_down_mbps')} "
                     f"tcp up/down={r.get('tcp_up_mbps')}/{r.get('tcp_down_mbps')} Mbit/s")
        dexec(self.server, ["pkill", "iperf3"], check=False)
        # CPU quotas now, then read every cgroup limit back
        for r in self.client_rows:
            sh(["docker", "update", *calibrate.cpu_args(r["cpus"]), r["container"]])
        for r in self.client_rows:
            c = r["container"]
            cg = {f: dexec(c, ["cat", f"/sys/fs/cgroup/{f}"]).strip()
                  for f in ("cpu.max", "memory.max", "memory.swap.max", "cpuset.cpus.effective")}
            r["cgroup"] = cg
            quota, period = cg["cpu.max"].split()
            if int(quota) != calibrate.quota_us(r["cpus"]) or int(period) != calibrate.CPU_PERIOD_US:
                failures.append(f"c{r['cid']} cpu.max {cg['cpu.max']} != {r['cpus']}")
            if cg["cpuset.cpus.effective"] != r["cpuset"]:
                failures.append(f"c{r['cid']} cpuset {cg['cpuset.cpus.effective']} != {r['cpuset']}")
            if cg["memory.swap.max"] != "0":
                failures.append(f"c{r['cid']} memory.swap.max {cg['memory.swap.max']} != 0")
            self.log(f"c{r['cid']} cpu.max={cg['cpu.max']} (slowdown {r['slowdown']}, {r['cpus_source']})")
        scg = {f: dexec(self.server, ["cat", f"/sys/fs/cgroup/{f}"]).strip()
               for f in ("cpu.max", "memory.max", "cpuset.cpus.effective")}
        self.manifest["server"] = {"container": self.server, "cpuset": self.placement["server_cpuset"], "cgroup": scg}
        self.manifest["clients"] = self.client_rows
        self.manifest["verification_failures"] = failures
        if failures and not self.args.ignore_verify:
            raise OrchestratorError("verification failed:\n  " + "\n  ".join(failures))

    def _iperf(self, container: str, extra: list[str], seconds: int = 3):
        """Receiver-side throughput in Mbit/s (None on failure). A run that produced no result
        (iperf3 error JSON, e.g. "the server is busy" right after the previous test, Phase 5:
        2 of ~200 dev runs) is retried up to twice; the pass criterion is unchanged."""
        for attempt in range(3):
            if attempt:
                time.sleep(2.0)
            res = sh(["docker", "exec", container, "iperf3", "-c", self.server, "-t", str(seconds), "-J", *extra],
                     check=False, timeout=60)
            try:
                end = json.loads(res.stdout)["end"]
                s = end.get("sum_received") or end["sum"]
                return round(s["bits_per_second"] / 1e6, 2)
            except (ValueError, KeyError, TypeError):
                continue
        return None

    # ---- timeline ---------------------------------------------------------------------------
    def build_timeline(self) -> dict:
        tl: dict = {}
        if self.scenario:
            _, tl = presets.network(self.scenario["network"], self.n)
        extra = self.cfg.get("timeline", {})
        tl = {"gilbert_elliott": tl.get("gilbert_elliott", []) + extra.get("gilbert_elliott", []),
              "events": tl.get("events", []) + extra.get("events", []), "trace": extra.get("trace")}
        if tl["trace"]:
            tl["trace"] = os.path.join(REPO, tl["trace"])
        base = {r["cid"]: (r["up"], r["down"]) for r in self.client_rows}
        horizon = float(self.cfg.get("server", {}).get("max_wall_s", 3600))
        tseed = int(extra.get("seed", self.seed))
        exp = timeline.expand(tl, base, tseed, horizon)
        for e in exp["events"]:  # loss/jitter PRNG seeds for timeline links too (paired runs)
            if e["kind"] == "link":
                e["up"] = seeded(e["up"], netem_seed(self.seed, e["cid"], f"up:{e['id']}"))
                e["down"] = seeded(e["down"], netem_seed(self.seed, e["cid"], f"down:{e['id']}"))
        exp["config"] = {k: v for k, v in tl.items() if v}
        self.write("timeline.json", exp)
        self.manifest["timeline"] = {"sha256": exp["sha256"], "n_events": len(exp["events"]),
                                     "seed": tseed, "tolerance_s": EVENT_TOLERANCE_S}
        return exp

    def go_and_wait(self, tl: dict):
        containers = {r["cid"]: r["container"] for r in self.client_rows}
        base = {r["cid"]: (r["up"], r["down"]) for r in self.client_rows}
        t0 = time.monotonic()
        self.hostload = hostload.HostLoad()
        self.hostload.start()
        open(os.path.join(self.out, "control", "start"), "w").close()
        self.manifest["start_signal_unix"] = time.time()
        if tl["events"]:
            self.runner = timeline.Runner(tl, containers, base, timeline.DockerBackend(sh, self.netctl), t0,
                                          log_path=os.path.join(self.out, "timeline_applied.jsonl"),
                                          on_log=self._log_event)
            self.runner.start()
        self.log(f"start signal sent ({len(tl['events'])} timeline events); waiting for server")
        limit = float(self.cfg.get("server", {}).get("max_wall_s", 3600)) + 120
        try:
            while time.monotonic() - t0 < limit:
                state = sh(["docker", "inspect", "-f", "{{.State.Status}} {{.State.ExitCode}}", self.server]).stdout.split()
                if state[0] == "exited":
                    self.manifest["server_exit_code"] = int(state[1])
                    return
                time.sleep(2)
            raise OrchestratorError("server did not finish in time")
        finally:
            self.hostload.stop()
            self.manifest["host_interference"] = self.hostload.summary()
            if self.runner:
                self.runner.stop()
                self.runner.join(30)
                self.manifest["timeline"]["result"] = self.runner.summary(EVENT_TOLERANCE_S)

    def _log_event(self, rec: dict):
        if rec.get("skipped"):
            return
        extra = f" rb_ok={rec.get('readback_ok')}" if "readback_ok" in rec else ""
        extra += f" deferred({rec['deferred']})" if rec.get("deferred") else ""
        extra += f" ERROR {rec.get('error')}" if rec.get("ok") is False else ""
        self.log(f"  event {rec['id']} c{rec['cid']} {rec['kind']}{'/' + rec['ge_state'] if rec.get('ge_state') else ''} "
                 f"planned {rec['t_planned']:.1f}s applied {rec.get('t_applied_end', float('nan')):.2f}s{extra}")

    # ---- results ----------------------------------------------------------------------------
    def collect(self):
        peaks = {}
        for c in [c for c in self.containers if c not in self.netctl.values()]:
            r = sh(["docker", "logs", c], check=False)
            text = r.stdout + r.stderr
            with open(os.path.join(self.out, "logs", f"{c.split('-', 2)[-1]}.log"), "w") as f:
                f.write(text)
            st = sh(["docker", "inspect", "-f", "{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}} {{.RestartCount}}", c], check=False).stdout.split()
            self.manifest.setdefault("exit", {})[c] = st
            for line in text.splitlines():
                if '"ev": "bye"' in line:
                    try:
                        peaks[c.split("-", 2)[-1]] = json.loads(line).get("memory_peak_mb")
                    except ValueError:
                        pass
        self.manifest["client_memory_peak_mb"] = peaks

    def plot(self):
        r = sh(["docker", "run", "--rm", "-v", f"{REPO}:/app:ro", "-v", f"{self.out}:/out", "-w", "/app",
                self.image, "python", "-m", "fl.plot", "/out"], check=False)
        if r.returncode != 0:
            self.manifest["warnings"].append(f"plot failed: {r.stderr[-300:]}")

    def cleanup(self):
        for c in self.containers:
            sh(["docker", "rm", "-f", c], check=False)
        sh(["docker", "network", "rm", self.net], check=False)

    def write(self, name, obj):
        with open(os.path.join(self.out, name), "w") as f:
            json.dump(obj, f, indent=1)

    def execute(self) -> int:
        rc = 1
        try:
            self.prepare()
            data = self.shards()
            self.start_containers(data)
            time.sleep(2)
            self.apply_links()
            self.verify()
            tl = self.build_timeline()
            self.go_and_wait(tl)
            self.collect()
            self.plot()
            rc = 0 if self.manifest.get("server_exit_code") == 0 else 1
        except OrchestratorError as e:
            self.log(f"ERROR: {e}")
            self.manifest["error"] = str(e)
            if self.containers:
                self.collect()
        finally:
            self.cleanup()
            self.manifest["finished_unix"] = time.time()
            if os.path.isdir(self.out):
                self.write("manifest.json", self.manifest)
                try:
                    from . import report
                    report.write(self.out)
                except Exception as e:  # the report is a convenience; never lose the run over it
                    self.log(f"report failed: {type(e).__name__}: {e}")
        summ = os.path.join(self.out, "summary.json")
        if os.path.exists(summ):
            s = json.load(open(summ))
            self.log(f"done: {s['stop_reason']} versions={s['versions']} final_acc={s['final_accuracy']} "
                     f"({s.get('eval_set')}) t={s['t_end_s']}s -> {os.path.relpath(self.out, REPO)}")
        for w in self.manifest["warnings"]:
            self.log(f"warning: {w}")
        return rc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--accept-warnings", action="store_true",
                    help="proceed despite placement warnings (e.g. too few cores)")
    ap.add_argument("--ignore-verify", action="store_true", help="do not abort on verification failures")
    args = ap.parse_args()
    with open(args.config, "rb") as f:
        cfg = tomllib.load(f)
    sys.exit(Run(cfg, args).execute())


if __name__ == "__main__":
    main()
