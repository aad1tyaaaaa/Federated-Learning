"""Run one FL experiment on the emulated testbed (host side, stdlib only).

  python3 -m emu.orchestrator configs/phase1_fedavg_smoke.toml [--seed N] [--accept-warnings]

Steps: host profile + placement -> data shards -> bridge network -> server + client
containers (cgroup limits from the placement and config) -> link shaping inside each client
-> verification (cgroup readback, ping, iperf3) -> start gate -> wait -> logs, manifest,
plots -> cleanup. Every run writes results/<run_id>/ with the resolved config, git commit,
host profile, verified manifest, events, eval curve and summary.

Hardware is never hard-coded. Cpusets come from emu/host_profile.placement(). Per-client
CPU quotas come from `cpus` in the config, or `speed` (provisional, uncalibrated) until
calibration exists.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib

from . import host_profile, links

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class OrchestratorError(Exception):
    pass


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


class Run:
    def __init__(self, cfg: dict, args):
        self.cfg, self.args = cfg, args
        self.seed = int(args.seed if args.seed is not None else cfg.get("seed", 0))
        self.name = cfg["name"]
        stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        self.run_id = f"{stamp}_{self.name}_s{self.seed}"
        self.out = os.path.join(REPO, "results", self.run_id)
        self.tag = f"fl6g-{stamp[-6:]}"
        self.net = f"{self.tag}-net"
        self.server = f"{self.tag}-server"
        self.image = cfg.get("image", "fl6g-torch:p1")
        self.clients_cfg = cfg["clients"]
        self.n = len(self.clients_cfg)
        self.manifest: dict = {"run_id": self.run_id, "warnings": []}
        self.containers: list[str] = []

    def log(self, msg):
        print(f"[{dt.datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

    # ---- preparation ------------------------------------------------------------------------
    def prepare(self):
        os.makedirs(os.path.join(self.out, "control"), exist_ok=True)
        os.makedirs(os.path.join(self.out, "logs"), exist_ok=True)
        shutil.copy(self.args.config, os.path.join(self.out, "config.toml"))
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
                f"CPU power profile {cf.get('power_profile')}/epp {cf.get('epp')}: quotas are not "
                "comparable to runs under another profile (see docs/TARGET_HOST.md)")
        self.manifest["image"] = {"name": self.image, "id": sh(["docker", "image", "inspect", "-f", "{{.Id}}", self.image]).stdout.strip()}

    def shards(self) -> str:
        d = self.cfg.get("data", {})
        alpha, n = float(d.get("alpha", 0.5)), self.n
        rel = f"shards/fmnist_K{n}_a{alpha:g}_s{self.seed}"
        if not os.path.exists(os.path.join(REPO, "data", rel, "partition.json")):
            self.log(f"making shards {rel}")
            sh(["docker", "run", "--rm", "-v", f"{REPO}:/app:ro", "-v", f"{REPO}/data:/data", "-w", "/app",
                self.image, "python", "-m", "fl.data", "make-shards", "--clients", str(n),
                "--alpha", str(alpha), "--seed", str(self.seed)])
        with open(os.path.join(REPO, "data", rel, "partition.json")) as f:
            part = json.load(f)
        self.write("partition.json", part)
        return "/data/" + rel

    def server_config(self) -> dict:
        s = self.cfg.get("server", {})
        strat = dict(self.cfg["strategy"])
        return {"run_id": self.run_id, "seed": self.seed, "model": self.cfg.get("model", "mcmahan_cnn"),
                "listen": f"0.0.0.0:{s.get('port', 7000)}", "min_clients": self.n,
                "start_file": "/out/control/start", "max_wall_s": s.get("max_wall_s", 3600),
                "out_dir": "/out", "strategy": strat,
                "eval": {"raw_dir": "/data/fashion-mnist", "samples": s.get("eval_samples", 10000),
                         "threads": s.get("threads", 2)}}

    # ---- containers -------------------------------------------------------------------------
    def common(self, mem: str) -> list[str]:
        return ["--network", self.net, "--memory", mem, "--memory-swap", mem,
                "-v", f"{REPO}:/app:ro", "-v", f"{REPO}/data:/data:ro", "-w", "/app",
                "--label", f"fl6g.run={self.run_id}"]

    def start_containers(self, shard_dir: str):
        sh(["docker", "network", "create", self.net])
        scfg = self.server_config()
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
            cpus = c.get("cpus", c.get("speed"))
            if cpus is None:
                raise OrchestratorError(f"client {i}: set `cpus` or `speed`")
            mem = c.get("memory", "768m")
            cpuset = self.placement["clients_cpuset"][i]
            self.containers.append(name)
            sh(["docker", "run", "-d", "--name", name, *self.common(mem), "--cap-add", "NET_ADMIN",
                "--cpuset-cpus", cpuset, "--cpus", str(cpus),
                self.image, "python", "-m", "fl.client", "--server", f"{self.server}:{port}",
                "--cid", str(i), "--shard", f"{shard_dir}/client_{i}.npz",
                "--model", self.cfg.get("model", "mcmahan_cnn"), "--threads", str(c.get("threads", 1))])
            self.client_rows.append({"cid": i, "container": name, "cpuset": cpuset, "cpus": float(cpus),
                                     "cpus_source": "cpus" if "cpus" in c else "speed (uncalibrated)",
                                     "memory": mem, "up": c.get("up"), "down": c.get("down"),
                                     "link": links.describe(c.get("up"), c.get("down"))})
        if any(r["cpus_source"] != "cpus" for r in self.client_rows):
            self.manifest["warnings"].append("CPU quotas taken from `speed` without calibration")

    def apply_links(self):
        for r in self.client_rows:
            for cmd in links.setup_ifb_cmds():
                dexec(r["container"], cmd)
            for cmd in links.link_cmds(r["up"], r["down"]):
                res = sh(["docker", "exec", r["container"], *cmd], check=False)
                if res.returncode != 0 and cmd[2] != "del":
                    raise OrchestratorError(f"{r['container']}: {' '.join(cmd)}: {res.stderr}")
            r["qdisc"] = dexec(r["container"], ["tc", "qdisc", "show"]).strip().splitlines()

    def verify(self):
        """Read back what was actually applied; fail the run if it doesn't match."""
        dexec(self.server, ["iperf3", "-s", "-D"])
        time.sleep(0.5)
        failures = []
        for r in self.client_rows:
            c = r["container"]
            cg = {f: dexec(c, ["cat", f"/sys/fs/cgroup/{f}"]).strip()
                  for f in ("cpu.max", "memory.max", "memory.swap.max", "cpuset.cpus.effective")}
            r["cgroup"] = cg
            quota, period = cg["cpu.max"].split()
            if abs(int(quota) / int(period) - r["cpus"]) > 1e-3:
                failures.append(f"c{r['cid']} cpu.max {cg['cpu.max']} != {r['cpus']}")
            if cg["cpuset.cpus.effective"] != r["cpuset"]:
                failures.append(f"c{r['cid']} cpuset {cg['cpuset.cpus.effective']} != {r['cpuset']}")
            r["ping"] = ping_stats(dexec(c, ["ping", "-q", "-c", "20", "-i", "0.1", self.server], check=False))
            exp = links.expected_rtt_ms(r["up"], r["down"])
            r["rtt_expected_ms"] = exp
            got = r["ping"].get("rtt_avg_ms")
            if got is None or abs(got - exp) > max(3.0, 0.1 * exp) + 1.0:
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
            self.log(f"c{r['cid']} cpuset={r['cpuset']} cpus={r['cpus']} {r['link']} rtt={got}ms "
                     f"udp up/down={r.get('udp_up_mbps')}/{r.get('udp_down_mbps')} "
                     f"tcp up/down={r.get('tcp_up_mbps')}/{r.get('tcp_down_mbps')} Mbit/s")
        dexec(self.server, ["pkill", "iperf3"], check=False)
        scg = {f: dexec(self.server, ["cat", f"/sys/fs/cgroup/{f}"]).strip()
               for f in ("cpu.max", "memory.max", "cpuset.cpus.effective")}
        self.manifest["server"] = {"container": self.server, "cpuset": self.placement["server_cpuset"], "cgroup": scg}
        self.manifest["clients"] = self.client_rows
        self.manifest["verification_failures"] = failures
        if failures and not self.args.ignore_verify:
            raise OrchestratorError("verification failed:\n  " + "\n  ".join(failures))

    def _iperf(self, container: str, extra: list[str], seconds: int = 3):
        """Receiver-side throughput in Mbit/s (None on failure)."""
        res = sh(["docker", "exec", container, "iperf3", "-c", self.server, "-t", str(seconds), "-J", *extra],
                 check=False, timeout=60)
        try:
            end = json.loads(res.stdout)["end"]
            s = end.get("sum_received") or end["sum"]
            return round(s["bits_per_second"] / 1e6, 2)
        except (ValueError, KeyError, TypeError):
            return None

    def go_and_wait(self):
        open(os.path.join(self.out, "control", "start"), "w").close()
        self.manifest["start_signal_unix"] = time.time()
        self.log("start signal sent; waiting for server")
        limit = float(self.cfg.get("server", {}).get("max_wall_s", 3600)) + 120
        t0 = time.time()
        while time.time() - t0 < limit:
            state = sh(["docker", "inspect", "-f", "{{.State.Status}} {{.State.ExitCode}}", self.server]).stdout.split()
            if state[0] == "exited":
                self.manifest["server_exit_code"] = int(state[1])
                return
            time.sleep(2)
        raise OrchestratorError("server did not finish in time")

    def collect(self):
        for c in self.containers:
            r = sh(["docker", "logs", c], check=False)
            with open(os.path.join(self.out, "logs", f"{c.split('-', 2)[-1]}.log"), "w") as f:
                f.write(r.stdout + r.stderr)
            st = sh(["docker", "inspect", "-f", "{{.State.Status}} {{.State.ExitCode}} {{.State.OOMKilled}}", c], check=False).stdout.split()
            self.manifest.setdefault("exit", {})[c] = st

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
            shard_dir = self.shards()
            self.start_containers(shard_dir)
            time.sleep(2)
            self.apply_links()
            self.verify()
            self.go_and_wait()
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
        summ = os.path.join(self.out, "summary.json")
        if os.path.exists(summ):
            s = json.load(open(summ))
            self.log(f"done: {s['stop_reason']} versions={s['versions']} final_acc={s['final_accuracy']} "
                     f"t={s['t_end_s']}s -> {os.path.relpath(self.out, REPO)}")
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
