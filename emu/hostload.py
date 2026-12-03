"""Host interference during a run: CPU used by processes outside the experiment.

The client cores are pinned (`--cpuset-cpus`) but not reserved: any host process (a
browser playing video, a desktop compositor) can run on them and slow the clients down,
which no quota readback shows. Phase 3 found exactly that on the dev laptop (Firefox's
media decoder at 1-2 cores doubled the in-run compute time of some DEV runs).

HostLoad samples /proc every `interval_s` seconds and attributes CPU time (utime + stime
deltas) to every process that is NOT in a Docker container and NOT Docker's own plumbing
or this orchestrator. The manifest gets `host_interference`: mean and max cores used by
those processes over the run, and the top processes by mean use. emu/batch.py marks a
run `invalid` when the mean exceeds its threshold, and runs the cell again.
"""
from __future__ import annotations

import os
import threading
import time

PLUMBING = {"dockerd", "containerd", "containerd-shim", "containerd-shim-runc-v2", "docker-proxy",
            "docker", "runc", "sg"}
TICK = os.sysconf("SC_CLK_TCK")


def _in_container(pid: str) -> bool:
    try:
        with open(f"/proc/{pid}/cgroup") as f:
            cg = f.read()
    except OSError:
        return True
    return "docker" in cg or "containerd" in cg


def snapshot(exclude: set[int]) -> dict[int, tuple[str, int]]:
    out = {}
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) in exclude:
            continue
        try:
            with open(f"/proc/{pid}/stat") as f:
                s = f.read()
        except OSError:
            continue
        comm = s[s.index("(") + 1:s.rindex(")")]
        fields = s[s.rindex(")") + 2:].split()
        ticks = int(fields[11]) + int(fields[12])  # utime + stime
        if comm in PLUMBING or comm.startswith("containerd-shim") or _in_container(pid):
            continue
        out[int(pid)] = (comm, ticks)
    return out


class HostLoad(threading.Thread):
    def __init__(self, interval_s: float = 5.0):
        super().__init__(daemon=True)
        self.interval_s = interval_s
        self.stop_flag = threading.Event()
        self.samples: list[float] = []
        self.by_comm: dict[str, float] = {}
        self.exclude = {os.getpid()}

    def run(self):
        prev, t_prev = snapshot(self.exclude), time.monotonic()
        while not self.stop_flag.wait(self.interval_s):
            cur, t = snapshot(self.exclude), time.monotonic()
            dt = t - t_prev
            total = 0.0
            for pid, (comm, ticks) in cur.items():
                if pid in prev and prev[pid][0] == comm:
                    cores = (ticks - prev[pid][1]) / TICK / dt
                    total += cores
                    self.by_comm[comm] = self.by_comm.get(comm, 0.0) + cores * dt
            self.samples.append(total)
            prev, t_prev = cur, t

    def stop(self):
        self.stop_flag.set()
        self.join(self.interval_s + 5)

    def summary(self) -> dict:
        if not self.samples:
            return {}
        dur = len(self.samples) * self.interval_s
        top = sorted(self.by_comm.items(), key=lambda kv: -kv[1])[:5]
        return {"interval_s": self.interval_s, "n_samples": len(self.samples),
                "other_cpu_cores_mean": round(sum(self.samples) / len(self.samples), 3),
                "other_cpu_cores_max": round(max(self.samples), 3),
                "top": [{"comm": c, "cores_mean": round(s / dur, 3)} for c, s in top]}
