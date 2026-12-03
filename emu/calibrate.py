"""CPU calibration: find the per-client CPU quota that gives each TARGET slowdown on THIS host.

  python3 -m emu.calibrate [--clients 4] [--model mcmahan_cnn] [--batch 32] [--accept-warnings]

Device profiles are slowdowns relative to the fastest client: 1x, 2x, 4x, 8x. A quota that
gives 4x on one laptop gives something else on another (frequency scaling makes quota ->
speed nonlinear; Phase 0 measured 11.7x at quota 0.25 on the dev laptop), so quotas are
always solved per host:

 1. One container per client slot, pinned to that slot's cpuset from the placement plan,
    runs `python -m fl.bench` (the training step of fl.train) continuously.
 2. Sweep: all slots together at each candidate quota (`docker update --cpus`), measure the
    MEAN per-step time in a window (steps that started inside the window only).
    Why the mean and not the median: CFS bandwidth control hands out CPU in 100 ms
    periods, so a throttled step's wall time is quantised to whole periods. The median
    then jumps by a full period between nearby quotas (25 % of the target at 4x: measured
    3.70x at quota 0.214 and 4.66x at 0.207 on the dev laptop), while the mean averages over
    the period phase and is what a round of K steps actually costs (K x mean). The median is
    still recorded.
 3. Solve: the 1x profile ("fastest device") is t_ref = the SLOWEST slot's median step time
    at quota 1.0, i.e. the fastest speed every slot can reach (cores of one CPU differ by
    up to ~13 % on the dev laptop). For slowdown s, interpolate in log-log space for the
    quota where the slot's mean step time is s * t_ref.
 4. Verify each system preset (homogeneous/mild/severe) with all clients running at their
    solved quotas at once; if a measured slowdown is off by more than the tolerance (5 %),
    correct that quota with the local log-log slope and re-measure (up to 6 rounds, half
    steps after an overshoot); the best round is re-measured once and that confirmation
    window is what the file reports.
    The verified quotas per preset are what runs use.

Calibrating with all slots busy at once matches the heaviest phase of a run (everyone
training); a lone client may run a little faster. Optional duty-cycle mode (--duty K,R):
each slot trains K steps, then idles until R s since the cycle start, which mimics a
synchronous round; it gets its own fingerprint. Quotas stay fixed during runs either way
(no online correction: async methods keep clients busy, sync ones idle, and load-dependent
quotas would give methods different hardware; planner decision, Phase 3). The result goes to
calibration/<fingerprint>.json with all raw samples. The fingerprint covers the host
(hostname, CPU model, logical CPUs, RAM), its power settings (governor, EPP, turbo, power
profile), the image, the cpusets and the workload (model, batch, threads). Any change ->
new fingerprint -> a non-smoke run refuses to start until the host is recalibrated.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
import statistics
import subprocess
import sys
import threading
import time

from . import host_profile, presets

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL_DIR = os.path.join(REPO, "calibration")
QUOTAS = [1.0, 0.8, 0.6, 0.45, 0.35, 0.25, 0.18, 0.12, 0.08]
SLOWDOWNS = [1, 2, 4, 8]
TOLERANCE = 0.05  # gate on the target host; the dev laptop uses --tolerance 0.10 (planner, Phase 2)
STAT = "mean_ms"  # see step 2 in the module doc


def sh(cmd, check=True, timeout=None):
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd)}\n{r.stdout}\n{r.stderr}")
    return r


CPU_PERIOD_US = 100_000
QUOTA_STEP_US = 1000  # 1 % of a CPU


def grid(q: float) -> float:
    """Quotas live on a 1 %-of-a-CPU grid. With Docker's systemd cgroup driver, systemd sets
    the quota as CPUQuotaPerSecUSec and rounds it UP to whole 10 ms per second, so 0.9128
    silently becomes 0.92 (measured: --cpu-quota 99600 -> cpu.max 100000). Keeping every
    quota on the grid makes the requested value the applied one, which calibration,
    runs and the cgroup readback can then agree on."""
    return max(QUOTA_STEP_US, int(round(q * CPU_PERIOD_US / QUOTA_STEP_US)) * QUOTA_STEP_US) / CPU_PERIOD_US


def quota_us(q: float) -> int:
    return int(round(grid(q) * CPU_PERIOD_US))


def cpu_args(q: float) -> list[str]:
    return ["--cpu-period", str(CPU_PERIOD_US), "--cpu-quota", str(quota_us(q))]


def identity(prof: dict, image_id: str, cpusets: list[str], model: str, batch: int, threads: int,
             duty: list | None = None) -> dict:
    """Host + workload identity; `duty` = [busy_steps, round_s] for a duty-cycle calibration
    (absent for the default continuous load, so existing fingerprints are unchanged)."""
    cf = prof["cpufreq"]
    ident = {"hostname": prof["hostname"], "cpu_model": prof["cpu"]["model"],
            "logical_cpus": prof["cpu"]["logical"],
            "mem_total_gib": round(prof["memory_mib"]["MemTotal"] / 1024),
            "governor": cf.get("governor"), "epp": cf.get("epp"), "no_turbo": cf.get("no_turbo"),
            "boost": cf.get("boost"), "power_profile": cf.get("power_profile"),
            "image_id": image_id, "cpusets": list(cpusets),
            "model": model, "batch": int(batch), "threads": int(threads)}
    if duty:
        ident["duty"] = {"busy_steps": int(duty[0]), "round_s": float(duty[1])}
    return ident


def fingerprint(ident: dict) -> str:
    return hashlib.sha256(json.dumps(ident, sort_keys=True).encode()).hexdigest()[:12]


def cal_path(fp: str) -> str:
    return os.path.join(CAL_DIR, f"{fp}.json")


def load(fp: str) -> dict | None:
    p = cal_path(fp)
    if not os.path.exists(p):
        return None
    with open(p) as f:
        return json.load(f)


def solve_quota(points: list[tuple[float, float]], target_ms: float) -> tuple[float, str | None]:
    """points: (quota, median step ms). Quota giving target_ms, log-log interpolation."""
    pts = sorted(points, key=lambda p: -p[0])  # quota descending -> time ascending
    if target_ms <= pts[0][1]:
        return pts[0][0], (None if target_ms >= 0.97 * pts[0][1] else "target faster than quota 1.0; clamped")
    for (q1, t1), (q2, t2) in zip(pts, pts[1:]):
        if t1 <= target_ms <= t2 and t2 > t1:
            f = (math.log(target_ms) - math.log(t1)) / (math.log(t2) - math.log(t1))
            return math.exp(math.log(q1) + f * (math.log(q2) - math.log(q1))), None
    (q1, t1), (q2, t2) = pts[-2], pts[-1]
    slope = (math.log(t2) - math.log(t1)) / (math.log(q2) - math.log(q1))
    return math.exp(math.log(q2) + (math.log(target_ms) - math.log(t2)) / slope), "extrapolated below the sweep"


def local_slope(points, q: float) -> float:
    """d log(t) / d log(q) near q (negative)."""
    pts = sorted(points, key=lambda p: -p[0])
    best = None
    for (q1, t1), (q2, t2) in zip(pts, pts[1:]):
        if q2 <= q <= q1 or best is None:
            best = (math.log(t2) - math.log(t1)) / (math.log(q2) - math.log(q1))
            if q2 <= q <= q1:
                break
    return min(best, -0.2) if best is not None else -1.0


class Stream(threading.Thread):
    """Collects (t_start, t_end, dt) of every benchmark step of one container."""

    def __init__(self, container: str):
        super().__init__(daemon=True)
        self.proc = subprocess.Popen(["docker", "logs", "-f", container], stdout=subprocess.PIPE,
                                     stderr=subprocess.DEVNULL, text=True)
        self.steps: list[tuple[float, float, float]] = []
        self.ready = threading.Event()

    def run(self):
        for line in self.proc.stdout:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("ready"):
                self.ready.set()
            elif "dt" in d:
                self.steps.append((d["t_end"] - d["dt"], d["t_end"], d["dt"]))

    def window(self, t0: float, t1: float) -> list[float]:
        return [s[2] for s in self.steps if s[0] >= t0 and s[1] <= t1]


class Calibrator:
    def __init__(self, a):
        self.a = a
        self.prof = host_profile.profile()
        self.place = host_profile.placement(self.prof["topology"], a.clients)
        if self.place["warnings"] and not a.accept_warnings:
            sys.exit("placement warnings (re-run with --accept-warnings):\n  " + "\n  ".join(self.place["warnings"]))
        self.image_id = sh(["docker", "image", "inspect", "-f", "{{.Id}}", a.image]).stdout.strip()
        self.ident = identity(self.prof, self.image_id, self.place["clients_cpuset"], a.model, a.batch, a.threads,
                              a.duty)
        if a.duty:  # every window must span whole busy/idle cycles
            a.min_window_s = max(a.min_window_s, 2 * float(a.duty[1]))
            a.max_window_s = max(a.max_window_s, 4 * float(a.duty[1]))
        self.fp = fingerprint(self.ident)
        self.names = [f"fl6g-cal-c{i}" for i in range(a.clients)]
        self.streams: list[Stream] = []

    def log(self, msg):
        print(f"[{dt.datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)

    def start(self):
        for n, cs in zip(self.names, self.place["clients_cpuset"]):
            sh(["docker", "rm", "-f", n], check=False)
            sh(["docker", "run", "-d", "--name", n, "--cpuset-cpus", cs, *cpu_args(1.0),
                "--memory", "768m", "--memory-swap", "768m", "-v", f"{REPO}:/app:ro", "-w", "/app",
                self.a.image, "python", "-m", "fl.bench", "--model", self.a.model,
                "--batch", str(self.a.batch), "--threads", str(self.a.threads),
                *(["--busy-steps", str(int(self.a.duty[0])), "--round-s", str(float(self.a.duty[1]))]
                  if self.a.duty else [])])
        self.streams = [Stream(n) for n in self.names]
        for s in self.streams:
            s.start()
        for s in self.streams:
            if not s.ready.wait(180):
                raise RuntimeError("benchmark containers did not start")

    def cleanup(self):
        for n in self.names:
            sh(["docker", "rm", "-f", n], check=False)

    def set_quotas(self, quotas):
        for n, q in zip(self.names, quotas):
            sh(["docker", "update", *cpu_args(q), n])

    def freq_mhz(self) -> list[float | None]:
        out = []
        for cs in self.place["clients_cpuset"]:
            v = host_profile.rd(f"/sys/devices/system/cpu/cpu{cs.split(',')[0].split('-')[0]}/cpufreq/scaling_cur_freq")
            out.append(int(v) / 1000 if v else None)
        return out

    def measure(self, quotas) -> list[dict]:
        """All slots at their quotas at once; per-slot step statistics from one window."""
        self.set_quotas(quotas)
        slowest = max(1.0 / max(q, 0.01) for q in quotas)
        time.sleep(2.0 + min(slowest * 0.15, 6.0))  # settle: let a step finish under the new quota
        t0 = time.time()
        freqs = []
        while True:
            time.sleep(1.0)
            freqs.append(self.freq_mhz())
            t1 = time.time()
            counts = [len(s.window(t0, t1)) for s in self.streams]
            if (min(counts) >= self.a.min_steps and t1 - t0 >= self.a.min_window_s) or t1 - t0 > self.a.max_window_s:
                break
        out = []
        for i, s in enumerate(self.streams):
            w = sorted(s.window(t0, t1))
            fs = sorted(f[i] for f in freqs if f[i])
            out.append({"quota": round(quotas[i], 4), "n": len(w),
                        "median_ms": round(1e3 * statistics.median(w), 2) if w else None,
                        "mean_ms": round(1e3 * statistics.fmean(w), 2) if w else None,
                        "p10_ms": round(1e3 * w[len(w) // 10], 2) if w else None,
                        "p90_ms": round(1e3 * w[(9 * len(w)) // 10], 2) if w else None,
                        "cpu_mhz_median": fs[len(fs) // 2] if fs else None,
                        "samples_ms": [round(1e3 * x, 2) for x in w]})
        return out

    def run(self) -> dict:
        a = self.a
        self.log(f"fingerprint {self.fp}; cpusets {self.place['clients_cpuset']}; "
                 f"power {self.ident['power_profile']}/{self.ident['epp']} no_turbo={self.ident['no_turbo']}")
        self.start()
        try:
            time.sleep(3)
            sweep = {}
            for q in a.quotas:
                rows = self.measure([q] * a.clients)
                sweep[f"{q:g}"] = rows
                self.log(f"quota {q:<5g} mean ms per slot: {[r['mean_ms'] for r in rows]} "
                         f"(median {[r['median_ms'] for r in rows]}) "
                         f"(n={[r['n'] for r in rows]}, MHz={[r['cpu_mhz_median'] for r in rows]})")
            points = {i: [(q, sweep[f"{q:g}"][i][STAT]) for q in a.quotas
                          if sweep[f"{q:g}"][i][STAT]] for i in range(a.clients)}
            t_ref = max(dict(points[i])[a.quotas[0]] for i in range(a.clients))
            warnings, solve = [], {}
            for i in range(a.clients):
                solve[str(i)] = {}
                for s in a.slowdowns:
                    q, w = solve_quota(points[i], s * t_ref)
                    solve[str(i)][str(s)] = grid(min(q, 1.0))
                    if w:
                        warnings.append(f"slot {i} slowdown {s}: {w}")
            self.log(f"t_ref {t_ref} ms; solved quotas {solve}")
            verified = {}
            for name, slows in presets.SYSTEM.items():
                if len(slows) != a.clients:
                    continue
                verified[name] = self.verify(name, slows, solve, points, warnings)
        finally:
            self.cleanup()
        result = {"fingerprint": self.fp, "identity": self.ident,
                  "created": dt.datetime.now().isoformat(timespec="seconds"),
                  "git": sh(["git", "-C", REPO, "rev-parse", "HEAD"], check=False).stdout.strip(),
                  "params": {"quotas": a.quotas, "slowdowns": a.slowdowns, "min_steps": a.min_steps,
                             "min_window_s": a.min_window_s, "max_window_s": a.max_window_s,
                             "tolerance": a.tolerance, "statistic": "mean per-step time (median recorded)",
                             "load": ("all slots busy at once" if not a.duty else
                                      f"duty cycle: {int(a.duty[0])} steps, then idle until "
                                      f"{float(a.duty[1])} s since the cycle start")},
                  "placement": self.place, "cpufreq": self.prof["cpufreq"],
                  "t_ref_ms": t_ref, "sweep": sweep, "solved": solve, "presets": verified,
                  "warnings": warnings}
        os.makedirs(CAL_DIR, exist_ok=True)
        with open(cal_path(self.fp), "w") as f:
            json.dump(result, f, indent=1)
        self.log(f"wrote {os.path.relpath(cal_path(self.fp), REPO)}")
        return result

    def verify(self, name, slows, solve, points, warnings) -> dict:
        """Measure all clients at once at their quotas; correct quotas that miss the target
        slowdown by > TOLERANCE using the local log-log slope (half steps when a client's
        error changes sign, i.e. the correction overshot). Keeps the best iteration and
        re-measures it once, so the reported error is not a lucky window."""
        quotas = [solve[str(i)][str(int(s))] for i, s in enumerate(slows)]
        history, prev_err, best = [], None, None

        def run_once(qs):
            rows = self.measure(qs)
            ref = statistics.median([r[STAT] for r, s in zip(rows, slows) if s == 1])
            achieved = [r[STAT] / ref for r in rows]
            err = [a / s - 1 for a, s in zip(achieved, slows)]
            h = {"quotas": [grid(q) for q in qs], "step_ms": [r[STAT] for r in rows],
                 "median_ms": [r["median_ms"] for r in rows], "achieved": [round(x, 3) for x in achieved],
                 "error_pct": [round(100 * e, 1) for e in err], "samples_ms": [r["samples_ms"] for r in rows]}
            history.append(h)
            self.log(f"verify {name} it{len(history) - 1}: quotas {[round(q, 3) for q in qs]} -> "
                     f"slowdown {[round(x, 2) for x in achieved]} (target {slows})")
            return h, err

        for it in range(self.a.max_iter):
            h, err = run_once(quotas)
            score = max(abs(e) for e in err)
            if best is None or score < best[0]:
                best = (score, list(quotas), len(history) - 1)
            if score <= TOLERANCE or it + 1 == self.a.max_iter:
                break
            for i, s in enumerate(slows):
                if abs(err[i]) > self.a.tolerance and not (err[i] > 0 and quotas[i] >= 1.0):
                    b = local_slope(points[i], quotas[i])
                    step = ((1 + err[i]) ** (-1.0 / b))
                    if prev_err is not None and prev_err[i] * err[i] < 0:
                        step = step ** 0.5
                    new_q = grid(min(1.0, quotas[i] * step))
                    if new_q == quotas[i]:  # at least one grid step towards the target
                        new_q = grid(min(1.0, quotas[i] + (0.01 if err[i] > 0 else -0.01)))
                    quotas[i] = new_q
            prev_err = err
        if best[2] != len(history) - 1:
            run_once(best[1])  # confirm the chosen quotas with a fresh window
        last = history[-1]
        ok = all(abs(e) <= 100 * self.a.tolerance for e in last["error_pct"])
        if not ok:
            warnings.append(f"preset {name}: residual error {last['error_pct']} % (confirmation window)")
        return {"slowdowns": slows, "quotas": last["quotas"], "step_ms": last["step_ms"],
                "achieved": last["achieved"], "error_pct": last["error_pct"], "ok": ok,
                "chosen_iteration": best[2],
                "iterations": [{k: v for k, v in h.items() if k != "samples_ms"} for h in history],
                "samples_ms": last["samples_ms"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clients", type=int, default=4)
    ap.add_argument("--image", default="fl6g-torch:p1")
    ap.add_argument("--model", default="mcmahan_cnn")
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--quotas", type=lambda s: [float(x) for x in s.split(",")], default=QUOTAS)
    ap.add_argument("--slowdowns", type=lambda s: [int(x) for x in s.split(",")], default=SLOWDOWNS)
    ap.add_argument("--min-steps", type=int, default=25)
    ap.add_argument("--min-window-s", type=float, default=12.0)
    ap.add_argument("--max-window-s", type=float, default=60.0)
    ap.add_argument("--max-iter", type=int, default=6)
    ap.add_argument("--tolerance", type=float, default=TOLERANCE,
                    help="max |measured/target slowdown - 1| per client (0.05 target host, 0.10 dev laptop)")
    ap.add_argument("--duty", type=lambda s: [float(x) for x in s.split(",")], default=None,
                    metavar="K,ROUND_S",
                    help="duty-cycle mode (planner, Phase 3; only if the target at fixed frequency still "
                         "shows >10%% in-run error): each slot runs K steps, then idles until ROUND_S "
                         "seconds since the cycle start, like a synchronous round. Separate fingerprint; "
                         "runs select it with [calibration] duty = [K, ROUND_S].")
    ap.add_argument("--accept-warnings", action="store_true")
    a = ap.parse_args()
    Calibrator(a).run()


if __name__ == "__main__":
    main()
