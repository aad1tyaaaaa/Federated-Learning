"""Describe the current host and propose container placement. Stdlib only, Linux only.

The project must run on a machine other than the dev laptop, so nothing in the testbed may
hard-code CPU numbers, core counts or memory sizes. This script is the single place that
reads them from the host.

  python3 -I scripts/host_profile.py                 # full profile JSON to stdout
  python3 -I scripts/host_profile.py --placement     # only the placement plan
  python3 -I scripts/host_profile.py --out FILE      # also write to FILE

Placement rules:
  * Group logical CPUs into physical cores (SMT siblings together).
  * On hybrid Intel CPUs (P + E cores), clients only use cores of ONE type, so that
    quota differences, not core types, create the heterogeneity.
  * Each client gets one logical CPU on its own physical core. If there are more cores than
    clients, the first core (and its siblings) goes to the server and the OS.
  * The server gets every logical CPU outside the clients' physical cores. Only if there
    are none does it fall back to the clients' SMT siblings. The tc sidecars use the
    server's cpuset. Every client whose physical core is shared with the server/sidecars is
    listed (`clients_sharing_server_core`) and warned about.
"""
import argparse, glob, json, os, platform, re, shutil, socket, subprocess, sys

SYS = "/sys/devices/system/cpu"


def rd(path, default=None):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


def parse_list(s):
    out = []
    for part in (s or "").split(","):
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-")
            out += range(int(a), int(b) + 1)
        else:
            out.append(int(part))
    return out


def fmt_list(cpus):
    return ",".join(str(c) for c in sorted(cpus))


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def topology():
    online = parse_list(rd(f"{SYS}/online", "0"))
    p_cpus = set(parse_list(rd("/sys/devices/cpu_core/cpus", "")))
    e_cpus = set(parse_list(rd("/sys/devices/cpu_atom/cpus", "")))
    hybrid = bool(p_cpus and e_cpus)
    cores = {}
    for c in online:
        key = (rd(f"{SYS}/cpu{c}/topology/physical_package_id", "0"),
               rd(f"{SYS}/cpu{c}/topology/core_id", str(c)))
        cores.setdefault(key, []).append(c)
    out = []
    for (pkg, core), cpus in sorted(cores.items(), key=lambda kv: min(kv[1])):
        first = min(cpus)
        kind = ("P" if first in p_cpus else "E" if first in e_cpus else "?") if hybrid else "uniform"
        max_khz = rd(f"{SYS}/cpu{first}/cpufreq/cpuinfo_max_freq")
        out.append({"package": int(pkg), "core_id": int(core), "cpus": sorted(cpus),
                    "type": kind, "max_mhz": int(max_khz) // 1000 if max_khz else None})
    return {"online": online, "hybrid": hybrid, "physical_cores": out}


def placement(topo, n_clients=4):
    cores = topo["physical_cores"]
    warnings = []
    if topo["hybrid"]:
        by_type = {}
        for c in cores:
            by_type.setdefault(c["type"], []).append(c)
        # Prefer the type that can host all clients plus a spare core for the server.
        ranked = sorted(by_type.items(), key=lambda kv: (len(kv[1]) < n_clients + 1,
                                                          len(kv[1]) < n_clients, kv[0] != "P"))
        ctype, pool = ranked[0]
        if len(pool) < n_clients:
            warnings.append(f"hybrid CPU: no core type has {n_clients} cores; mixing types")
            pool = cores
        else:
            warnings.append(f"hybrid CPU: clients use {ctype}-cores only")
    else:
        pool = cores
    if len(pool) > n_clients:
        client_cores = pool[1 : n_clients + 1]  # leave the first core to server + OS
    elif len(pool) == n_clients:
        client_cores = pool
    else:
        client_cores = [pool[i % len(pool)] for i in range(n_clients)]
        warnings.append(f"only {len(pool)} usable physical cores for {n_clients} clients: "
                        "clients share cores; heterogeneity results will be noisy")
    clients = [[c["cpus"][0]] for c in client_cores]
    client_core_cpus = {x for c in client_cores for x in c["cpus"]}
    used = {c[0] for c in clients}
    # Server (+ its eval thread + the per-client tc sidecars, which run on the server's
    # cpuset) avoids the clients' physical cores entirely when possible, else uses their
    # SMT siblings, else everything.
    server = ([c for c in topo["online"] if c not in client_core_cpus]
              or [c for c in topo["online"] if c not in used] or topo["online"])
    # Planner (Phase 4): report every client whose physical core is shared with the
    # server/sidecars (SMT sibling or same CPU), and warn, so a slower in-run client can be
    # traced to placement. Zero when the host has > n_clients usable physical cores.
    server_set = set(server)
    shared = [i for i, c in enumerate(client_cores) if server_set & set(c["cpus"])]
    if shared:
        warnings.append("server and tc sidecars share a physical core (SMT sibling or same CPU) "
                        f"with client(s) {shared}: those clients can run slower than calibrated; "
                        f"needs > {n_clients} usable physical cores to avoid")
    return {"n_clients": n_clients,
            "clients_cpuset": [fmt_list(c) for c in clients],
            "server_cpuset": fmt_list(server),
            "bench_cpuset": fmt_list(clients[0]),
            "clients_sharing_server_core": shared,
            "warnings": warnings}


def memory():
    info = {}
    for line in (rd("/proc/meminfo", "") or "").splitlines():
        k, v = line.split(":", 1)
        info[k] = int(v.split()[0]) // 1024  # MiB
    return {k: info.get(k) for k in ("MemTotal", "MemAvailable", "SwapTotal", "SwapFree")}


def cpu_model():
    for line in (rd("/proc/cpuinfo", "") or "").splitlines():
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return platform.processor() or None


def cpufreq():
    c0 = f"{SYS}/cpu0/cpufreq"
    return {
        "driver": rd(f"{c0}/scaling_driver"),
        "governor": rd(f"{c0}/scaling_governor"),
        "epp": rd(f"{c0}/energy_performance_preference"),
        "no_turbo": rd(f"{SYS}/intel_pstate/no_turbo"),
        "boost": rd(f"{SYS}/cpufreq/boost"),
        "min_perf_pct": rd(f"{SYS}/intel_pstate/min_perf_pct"),
        "power_profile": run(["powerprofilesctl", "get"]) if shutil.which("powerprofilesctl") else None,
        "platform_profile": rd("/sys/firmware/acpi/platform_profile"),
        "on_ac": any(rd(p) == "1" for p in glob.glob("/sys/class/power_supply/*/online")) or None,
    }


def kernel_modules():
    loaded = {l.split()[0] for l in (rd("/proc/modules", "") or "").splitlines()}
    rel = platform.release()
    cfg = rd(f"/boot/config-{rel}", "") or ""
    out = {}
    for mod, key in (("sch_netem", "CONFIG_NET_SCH_NETEM"), ("sch_tbf", "CONFIG_NET_SCH_TBF"),
                     ("ifb", "CONFIG_IFB"), ("sch_htb", "CONFIG_NET_SCH_HTB")):
        m = re.search(rf"^{key}=(\w)", cfg, re.M)
        out[mod] = {"config": m.group(1) if m else "unknown", "loaded": mod in loaded}
    return out


def docker_info():
    if not shutil.which("docker"):
        return {"installed": False}
    fmt = ('{"server":"{{.ServerVersion}}","cgroup_driver":"{{.CgroupDriver}}",'
           '"cgroup_version":"{{.CgroupVersion}}","storage":"{{.Driver}}",'
           '"data_root":"{{.DockerRootDir}}","os":"{{.OperatingSystem}}",'
           '"security":"{{join .SecurityOptions ","}}"}')
    raw = run(["docker", "info", "--format", fmt])
    info = {"installed": True, "client": run(["docker", "version", "--format", "{{.Client.Version}}"]),
            "context": run(["docker", "context", "show"])}
    if raw:
        d = json.loads(raw)
        d["rootless"] = "rootless" in d.get("security", "")
        d["docker_desktop"] = "Docker Desktop" in d.get("os", "")
        info.update(d)
    else:
        info["daemon_reachable"] = False
    return info


def profile():
    osr = {}
    for line in (rd("/etc/os-release", "") or "").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            osr[k] = v.strip('"')
    topo = topology()
    cg_root = "/sys/fs/cgroup"
    return {
        "hostname": socket.gethostname(),
        "os": {"pretty": osr.get("PRETTY_NAME"), "id": osr.get("ID"),
               "codename": osr.get("UBUNTU_CODENAME") or osr.get("VERSION_CODENAME"),
               "kernel": platform.release(), "arch": platform.machine()},
        "cpu": {"model": cpu_model(), "logical": len(topo["online"]),
                "physical": len(topo["physical_cores"]), "hybrid": topo["hybrid"]},
        "topology": topo,
        "memory_mib": memory(),
        "cpufreq": cpufreq(),
        "cgroup": {"v2": os.path.exists(f"{cg_root}/cgroup.controllers"),
                   "controllers": rd(f"{cg_root}/cgroup.controllers")},
        "kernel_modules": kernel_modules(),
        "docker": docker_info(),
        "python": sys.version.split()[0],
        "placement": placement(topo),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--placement", action="store_true")
    ap.add_argument("--clients", type=int, default=4)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.placement:
        out = placement(topology(), a.clients)
    else:
        out = profile()
        if a.clients != 4:
            out["placement"] = placement(out["topology"], a.clients)
    text = json.dumps(out, indent=1)
    if a.out:
        with open(a.out, "w") as f:
            f.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
