"""Short markdown report for one run directory (written by the orchestrator, small, tracked).

  python3 -m emu.report results/<run_id>
"""
from __future__ import annotations

import csv
import json
import os
import sys


def _load(path, default=None):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _fmt(x, nd=2):
    return "" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def write(run: str) -> str:
    m = _load(os.path.join(run, "manifest.json"), {})
    s = _load(os.path.join(run, "summary.json"), {})
    tl = _load(os.path.join(run, "timeline.json"), {"events": []})
    applied = []
    p = os.path.join(run, "timeline_applied.jsonl")
    if os.path.exists(p):
        applied = [json.loads(l) for l in open(p)]
    ev = []
    p = os.path.join(run, "eval.csv")
    if os.path.exists(p):
        ev = sorted(csv.DictReader(open(p)), key=lambda r: int(r["version"]))
    L = [f"# Run {m.get('run_id')}", ""]
    sc = m.get("scenario") or {}
    cal = m.get("calibration", {})
    L += [f"- label: **{m.get('label')}**; scenario: network={sc.get('network')}, system={sc.get('system')}, "
          f"alpha={sc.get('alpha')}; seed={m.get('seed')}, data_seed={m.get('data_seed')}",
          f"- eval set: **{m.get('eval_set')}**; stop: {s.get('stop_reason')}; versions: {s.get('versions')}; "
          f"wall clock: {_fmt(s.get('t_end_s'), 1)} s",
          f"- git: {m.get('git', {}).get('commit', '')[:10]} dirty={m.get('git', {}).get('dirty')}; "
          f"calibration: {cal.get('fingerprint')} ({'found' if cal.get('found') else 'NONE'})",
          f"- CPU: power profile {m.get('cpufreq', {}).get('power_profile')}, epp {m.get('cpufreq', {}).get('epp')}, "
          f"no_turbo {m.get('cpufreq', {}).get('no_turbo')}; round timeout {m.get('round_timeout_s')} s", ""]
    if m.get("clients"):
        L += ["| client | slowdown | quota | calibrated step ms | link | RTT ms | TCP up/down Mbit/s |",
              "|---|---|---|---|---|---|---|"]
        for r in m["clients"]:
            L.append(f"| c{r['cid']} | {r.get('slowdown')} | {_fmt(r.get('cpus'), 3)} | {r.get('step_ms_calibrated')} | "
                     f"{r.get('link')} | {r.get('ping', {}).get('rtt_avg_ms')} | "
                     f"{r.get('tcp_up_mbps')}/{r.get('tcp_down_mbps')} |")
        L.append("")
    mt = s.get("metrics") or {}
    if mt:
        tt = mt.get("time_to_target") or {}
        tr = s.get("traffic") or {}
        L += ["## Metrics (fl/metrics.py)", "",
              f"- strategy: {(s.get('strategy') or {}).get('name')}; accuracy-time area "
              f"{_fmt(mt.get('acc_time_area'), 4)} over a {mt.get('time_budget_s')} s budget; "
              f"final accuracy {_fmt(mt.get('final_accuracy'), 4)}",
              f"- time to target {tt.get('target')}: "
              + ("not reached (censored)" if tt.get("censored") else f"{_fmt(tt.get('t_s'), 1)} s"),
              f"- accepted updates per client: {mt.get('accepted_by_client')}",
              f"- traffic: down {tr.get('bytes_down', 0) / 1e6:.1f} MB (method extras "
              f"{tr.get('extra_down', 0) / 1e6:.1f}), up {tr.get('bytes_up', 0) / 1e6:.1f} MB "
              f"(extras {tr.get('extra_up', 0) / 1e6:.1f})"]
        st = mt.get("staleness") or {}
        if st.get("n"):
            L.append(f"- staleness of accepted updates (versions): mean {st.get('mean')}, p50 {st.get('p50')}, "
                     f"p95 {st.get('p95')}, max {st.get('max')}; per client: " + ", ".join(
                         f"c{c} mean {v.get('mean')} / p95 {v.get('p95')} / max {v.get('max')} (n={v.get('n')})"
                         for c, v in (st.get("per_client") or {}).items()))
        if mt.get("rejected_by_reason"):
            L.append(f"- rejected updates by reason: {mt['rejected_by_reason']}")
        pl = m.get("placement") or {}
        if pl.get("clients_sharing_server_core"):
            L.append(f"- placement: clients {pl['clients_sharing_server_core']} share a physical core "
                     "with the server / tc sidecars (SMT sibling)")
        sl = mt.get("achieved_slowdown") or {}
        if sl:
            L.append("- achieved slowdown (in-run ms/step; target): " + ", ".join(
                f"c{c} {v['step_ms']} ms = {v['achieved']}x ({v['target']}x)" for c, v in sl.items()))
        L.append("")
    if ev:
        L += ["## Accuracy vs wall clock", "", "| version | t (s) | accuracy | loss |", "|---|---|---|---|"]
        for r in ev:
            L.append(f"| {r['version']} | {float(r['t_commit_s']):.1f} | {float(r['accuracy']):.4f} | {float(r['loss']):.4f} |")
        L.append("")
    tm = s.get("timing", {})
    if tm.get("clients"):
        L += ["## Per-task timing (medians, s)", "",
              f"Clock: {tm.get('clock')}. download = server dispatch -> client has the model; "
              "queue = waiting behind an earlier task; compute = local training; upload = client "
              "starts sending -> server has the update; idle = update accepted -> next task.", "",
              "| client | tasks | download | queue | compute | upload | turnaround | idle wait |",
              "|---|---|---|---|---|---|---|---|"]
        for cid, d in tm["clients"].items():
            g = lambda k: _fmt((d.get(k) or {}).get("median"))
            L.append(f"| c{cid} | {d.get('n_tasks')} | {g('download_s')} | {g('queue_s')} | {g('compute_s')} | "
                     f"{g('upload_s')} | {g('turnaround_s')} | {g('idle_wait_s')} |")
        comp = {int(c): (d.get("compute_s") or {}).get("median") for c, d in tm["clients"].items()}
        rows = {r["cid"]: r for r in m.get("clients", [])}
        k = int(_load(os.path.join(run, "server_config.json"), {}).get("strategy", {}).get("client", {}).get("local_steps") or 0)
        ones = [comp[c] for c in comp if rows.get(c, {}).get("slowdown") == 1.0 and comp[c]]
        if ones and k:
            ref = sorted(ones)[len(ones) // 2]
            L += ["", "In-run compute vs calibration (median per task; step = compute / K):", "",
                  "| client | target slowdown | in-run slowdown | in-run step ms | calibrated step ms |",
                  "|---|---|---|---|---|"]
            for c in sorted(comp):
                r = rows.get(c, {})
                if comp[c]:
                    L.append(f"| c{c} | {r.get('slowdown')} | {comp[c] / ref:.2f} | {1e3 * comp[c] / k:.0f} | "
                             f"{r.get('step_ms_calibrated')} |")
        L += ["", f"Round time: {tm.get('round_s')}; aggregation: {tm.get('aggregation_s')}"]
        if m.get("predicted_round"):
            L.append(f"Predicted healthy round (emu/runlength.py): {m['predicted_round']['round_s']} s")
        L.append("")
    if tl.get("events"):
        res = (m.get("timeline") or {}).get("result", {})
        L += ["## Timeline: planned vs applied", "",
              f"{len(tl['events'])} events (sha {tl.get('sha256')}); tolerance {res.get('tolerance_s')} s; "
              f"lag median/max {res.get('lag_s')}; late {res.get('late')}; failed {res.get('failed')}; "
              f"readback mismatches {res.get('readback_mismatch')}; skipped (run ended) {res.get('skipped')}", "",
              "| id | client | event | planned s | applied s | lag s | tc readback ok | note |",
              "|---|---|---|---|---|---|---|---|"]
        by_id = {r["id"]: r for r in applied}
        for e in tl["events"]:
            r = by_id.get(e["id"], {})
            note = r.get("skipped") or r.get("deferred") or r.get("error") or e.get("ge_state") or ""
            L.append(f"| {e['id']} | c{e['cid']} | {e['kind']} | {e['t']:.1f} | {_fmt(r.get('t_applied_end'))} | "
                     f"{_fmt(r.get('lag_s'))} | {r.get('readback_ok', '')} | {note} |")
        L.append("")
    L += ["## Counters and memory", "", f"- counters: {s.get('counters')}",
          f"- traffic: sent {s.get('bytes_sent', 0) / 1e6:.1f} MB, received {s.get('bytes_recv', 0) / 1e6:.1f} MB",
          f"- peak memory (MB): clients {m.get('client_memory_peak_mb')}, "
          f"server {s.get('server_cgroup', {}).get('memory_peak_mb')}"]
    hi = m.get("host_interference") or {}
    if hi:
        L.append(f"- host interference (CPU of non-experiment processes, emu/hostload.py): mean "
                 f"{hi.get('other_cpu_cores_mean')} cores, max {hi.get('other_cpu_cores_max')}; top "
                 + ", ".join(f"{t['comm']} {t['cores_mean']}" for t in hi.get("top", [])))
    if m.get("warnings"):
        L += ["", "Warnings:"] + [f"- {w}" for w in m["warnings"]]
    out = os.path.join(run, "report.md")
    with open(out, "w") as f:
        f.write("\n".join(L) + "\n")
    return out


if __name__ == "__main__":
    print(write(sys.argv[1]))
