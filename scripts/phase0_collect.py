"""Combine Phase 0 outputs for ONE host into results/phase0_<host>.json with pass/fail checks.

  python3 -I scripts/phase0_collect.py --profile P.json --net NET.log --bench BENCH.log --out OUT.json

Checks use tolerances, not exact values, so the same script judges any target machine.
Exit code 0 = all required checks passed, 1 = something failed (details in the JSON).
"""
import argparse, json, re, statistics, subprocess, sys

TOL = {
    "netem_rtt_ms": (100.0, 5.0),     # configured 100 ms one-way delay on egress
    "netem_loss_pct": (0.3, 4.5),     # configured 2 %, n=500 -> allow sampling noise
    "tbf_10_mbps": (10.0, 0.15),      # +-15 %
    "chain_rtt_ms": (50.0, 5.0),
    "chain_5_mbps": (5.0, 0.20),
}


def section(text, title):
    m = re.search(rf"### {re.escape(title)}.*?\n(.*?)(?=\n### |\Z)", text, re.S)
    return m.group(1) if m else ""


def ping_stats(block):
    loss = re.search(r"(\d+) packets transmitted, (\d+) received.*?([\d.]+)% packet loss", block)
    rtt = re.search(r"= ([\d.]+)/([\d.]+)/([\d.]+)/([\d.]+) ms", block)
    out = {}
    if loss:
        tx, rx = int(loss.group(1)), int(loss.group(2))
        out.update(sent=tx, received=rx, loss_pct=round(100 * (tx - rx) / tx, 2))
    if rtt:
        out.update(rtt_min_ms=float(rtt.group(1)), rtt_avg_ms=float(rtt.group(2)),
                   rtt_max_ms=float(rtt.group(3)))
    return out


def iperf_receiver(block):
    m = re.findall(r"([\d.]+) Mbits/sec\s+receiver", block)
    return float(m[-1]) if m else None


def parse_net(text):
    net = {
        "baseline_ping": ping_stats(section(text, "baseline ping")),
        "netem_ping": ping_stats(section(text, "ping with netem")),
        "baseline_iperf3_mbps": iperf_receiver(section(text, "baseline iperf3")),
        "tbf_iperf3_mbps": iperf_receiver(section(text, "tbf: rate 10mbit")),
    }
    chain = section(text, "netem + tbf combined")
    net["chain_ping"] = ping_stats(chain)
    net["chain_iperf3_mbps"] = iperf_receiver(chain)
    net["ifb"] = "ifb: ok" in text
    cg = {}
    for k in ("cpu.max", "memory.max", "memory.swap.max", "cpuset.cpus.effective"):
        m = re.search(rf"^{re.escape(k)} = (.*)$", text, re.M)
        cg[k] = m.group(1).strip() if m else None
    net["cgroup_readback"] = cg
    return net


def within(v, center, tol, rel=False):
    if v is None:
        return False
    return abs(v - center) <= (tol * center if rel else tol)


def checks(net, profile):
    c = {}
    c["docker_daemon"] = bool(profile.get("docker", {}).get("server"))
    c["docker_not_desktop"] = not profile.get("docker", {}).get("docker_desktop", False)
    c["cgroup_v2"] = bool(profile.get("cgroup", {}).get("v2"))
    c["netem_delay"] = within(net["netem_ping"].get("rtt_avg_ms"), *TOL["netem_rtt_ms"])
    lo, hi = TOL["netem_loss_pct"]
    loss = net["netem_ping"].get("loss_pct")
    c["netem_loss"] = loss is not None and lo <= loss <= hi
    c["tbf_rate"] = within(net["tbf_iperf3_mbps"], *TOL["tbf_10_mbps"], rel=True)
    c["netem_tbf_chain"] = (within(net["chain_ping"].get("rtt_avg_ms"), *TOL["chain_rtt_ms"])
                            and within(net["chain_iperf3_mbps"], *TOL["chain_5_mbps"], rel=True))
    c["ifb"] = net["ifb"]
    cg = net["cgroup_readback"]
    c["cgroup_cpu_max"] = cg["cpu.max"] == "50000 100000"
    c["cgroup_memory_max"] = cg["memory.max"] == str(512 * 2**20)
    c["cgroup_cpuset"] = cg["cpuset.cpus.effective"] in ("0-1", "0,1")
    return c


def summarize_bench(runs, profile):
    iso = [r for r in runs if r["label"].startswith("isolated")]
    conc = [r for r in runs if r["label"].startswith("concurrent")]
    out = {"isolated": iso, "concurrent": conc}
    if conc:
        ref = conc[0]["samples_per_s"]
        out["concurrent_relative_speed"] = {r["label"]: round(r["samples_per_s"] / ref, 3) for r in conc}
    peaks = [r["peak_rss_mb"] for r in runs]
    if peaks:
        client_peak = max(peaks)
        server_est = client_peak  # same image + test set; refine once the server exists
        n = len(conc) or 4
        avail = profile.get("memory_mib", {}).get("MemAvailable") or 0
        need_peak = round(n * client_peak + server_est)
        out["memory"] = {
            "client_peak_rss_mb": client_peak,
            "server_peak_est_mb": server_est,
            "all_peak_est_mb": need_peak,
            "host_available_mb_at_profile": avail,
            "headroom_mb": avail - need_peak,
            "fits": avail - need_peak > 500,
        }
    # Frequency spread across runs: a large spread means quotas won't scale linearly.
    mhz = [r["cpu_mhz_during"]["median"] for r in runs if r.get("cpu_mhz_during")]
    if mhz:
        out["cpu_mhz_median_range"] = [min(mhz), max(mhz)]
        out["frequency_stable"] = (max(mhz) - min(mhz)) / max(mhz) < 0.10
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True)
    ap.add_argument("--net", required=True)
    ap.add_argument("--bench", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    profile = json.load(open(a.profile))
    net = parse_net(open(a.net).read())
    runs = [json.loads(l) for l in open(a.bench) if l.startswith("{")]
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout.strip())
    except OSError:
        commit, dirty = None, None
    c = checks(net, profile)
    bench = summarize_bench(runs, profile)
    out = {"schema_version": 2, "host": profile.get("hostname"), "git": {"commit": commit, "dirty": dirty},
           "checks": c, "all_required_passed": all(c.values()),
           "warnings": list(profile.get("placement", {}).get("warnings", [])),
           "profile": profile, "net": net, "bench": bench}
    if bench.get("frequency_stable") is False:
        out["warnings"].append("CPU clock varied >10% across runs: fix the CPU frequency/power "
                               "profile before calibrating quotas (see docs/TARGET_HOST.md)")
    if bench.get("memory", {}).get("fits") is False:
        out["warnings"].append("estimated peak memory leaves <500 MB headroom")
    json.dump(out, open(a.out, "w"), indent=1)
    print(json.dumps({"host": out["host"], "checks": c, "warnings": out["warnings"],
                      "relative_speed": bench.get("concurrent_relative_speed"),
                      "memory": bench.get("memory"), "mhz_range": bench.get("cpu_mhz_median_range")}, indent=1))
    sys.exit(0 if out["all_required_passed"] else 1)


if __name__ == "__main__":
    main()
