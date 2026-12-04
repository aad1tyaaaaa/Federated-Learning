"""Plots for one or more runs.

  python -m fl.plot /out                          # single run -> /out/plot.png
  python -m fl.plot RUN_A RUN_B --out cmp.png     # overlay accuracy vs wall clock

Single-run figure: (1) accuracy vs wall-clock time, (2) accuracy vs model version,
(3) per-client timeline: each task from dispatch to accepted/rejected/expired, which shows
heterogeneity and stragglers directly.
"""
from __future__ import annotations

import argparse
import csv
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def read_eval(run):
    with open(os.path.join(run, "eval.csv")) as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["version"]))
    return ([float(r["t_commit_s"]) for r in rows], [int(r["version"]) for r in rows],
            [float(r["accuracy"]) for r in rows])


def read_mb(run):
    """(cumulative MB down + up at each evaluated version's commit, accuracy); runs from
    before Phase 5 have no byte columns -> ([], [])."""
    with open(os.path.join(run, "eval.csv")) as f:
        rows = sorted(csv.DictReader(f), key=lambda r: int(r["version"]))
    rows = [r for r in rows if r.get("bytes_down") not in (None, "")]
    return ([(int(r["bytes_down"]) + int(r["bytes_up"])) / 1e6 for r in rows],
            [float(r["accuracy"]) for r in rows])


def read_events(run):
    with open(os.path.join(run, "events.jsonl")) as f:
        return [json.loads(l) for l in f]


def label(run):
    try:
        s = json.load(open(os.path.join(run, "summary.json")))
        return f"{s['strategy']['name']}: {s['run_id']}"
    except (OSError, KeyError, ValueError):
        return os.path.basename(os.path.normpath(run))


def shade_outages(run, ax, t_end):
    """Applied timeline events (orchestrator runs only), drawn behind the task bars.
    Times are relative to the start signal, which precedes the server's t=0 by <0.2 s."""
    p = os.path.join(run, "timeline_applied.jsonl")
    if not os.path.exists(p):
        return
    recs = [json.loads(l) for l in open(p)]
    recs = sorted((r for r in recs if "t_applied_end" in r), key=lambda r: r["t_applied_end"])
    pairs = {"pause": ("unpause", "tab:purple"), "blackhole_on": ("blackhole_off", "black"),
             "kill": ("start", "tab:red")}
    open_: dict = {}
    for r in recs:
        k, c, t = r["kind"], r["cid"], r["t_applied_end"]
        if k in pairs:
            open_[(c, pairs[k][0])] = (t, pairs[k][1])
        elif (c, k) in open_:
            t0, col = open_.pop((c, k))
            ax.barh(c, t - t0, left=t0, height=0.95, color=col, alpha=0.18, zorder=0)
        if k == "link" and r.get("ge_state"):
            if r["ge_state"] == "bad":
                open_[(c, "ge")] = (t, "gold")
            elif (c, "ge") in open_:
                t0, col = open_.pop((c, "ge"))
                ax.barh(c, t - t0, left=t0, height=0.95, color=col, alpha=0.25, zorder=0)
    for (c, _), (t0, col) in open_.items():
        ax.barh(c, max(t_end - t0, 0), left=t0, height=0.95, color=col, alpha=0.2, zorder=0)


def single(run, out):
    t, v, acc = read_eval(run)
    ev = read_events(run)
    fig, ax = plt.subplots(3, 1, figsize=(9, 10), gridspec_kw={"height_ratios": [2, 2, 1.6]})
    ax[0].plot(t, acc, marker="o", ms=3)
    ax[0].set(xlabel="wall-clock time since start (s)", ylabel="test accuracy", title=label(run))
    ax[1].plot(v, acc, marker="o", ms=3, color="tab:green")
    ax[1].set(xlabel="global model version", ylabel="test accuracy")
    for a in ax[:2]:
        a.grid(alpha=0.3)
    sent = {e["task"]: e for e in ev if e["ev"] == "dispatch"}
    colors = {"update_accepted": "tab:blue", "update_rejected": "tab:red", "task_expired": "tab:orange",
              "task_cancelled": "tab:gray"}
    for e in ev:
        if e["ev"] in colors and e.get("task") in sent and e.get("t") is not None:
            d = sent[e["task"]]
            ax[2].barh(e["cid"], e["t"] - d["t"], left=d["t"], height=0.6, color=colors[e["ev"]],
                       alpha=0.8, edgecolor="white", linewidth=0.8)
    for e in ev:
        if e["ev"] == "commit":
            ax[2].axvline(e["t"], color="k", lw=0.5, alpha=0.3)
    shade_outages(run, ax[2], t_end=max([e["t"] for e in ev if e.get("t") is not None] or [0]))
    ax[2].set(xlabel="wall-clock time (s)", ylabel="client", title="tasks: blue=accepted, red=rejected, "
              "orange=expired, grey=cancelled; lines=commits\nshaded: sleep (purple), blackhole (black), "
              "crash (red), bad channel state (yellow)")
    ax[2].invert_yaxis()
    fig.tight_layout()
    fig.savefig(out, dpi=110)


def overlay(runs, out, labels=None, title=None, budget=None, ylabel="accuracy", x="time"):
    """Accuracy vs wall clock of several runs, drawn as steps (the accuracy-time area of
    fl/metrics.py integrates exactly this curve up to the budget). x="mb": accuracy vs
    cumulative traffic (MB down + up, all clients, incl. method extras; planner, Phase 5)."""
    fig, ax = plt.subplots(figsize=(9, 5))
    for i, r in enumerate(runs):
        if x == "mb":
            mb, acc = read_mb(r)
            ax.step(mb, acc, where="post", marker="o", ms=2.5, label=labels[i] if labels else label(r))
            continue
        t, _, acc = read_eval(r)
        if budget and t and t[-1] < budget:
            t, acc = t + [budget], acc + [acc[-1]]  # held until the budget
        ax.step(t, acc, where="post", marker="o", ms=2.5, label=labels[i] if labels else label(r))
    if budget:
        ax.axvline(budget, color="0.5", lw=0.8, ls="--")
        ax.set_xlim(0, budget * 1.02)
    ax.set(xlabel="cumulative traffic, MB (down + up)" if x == "mb" else "wall-clock time since start (s)",
           ylabel=ylabel)
    if title:
        ax.set_title(title, fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out, dpi=110)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out")
    ap.add_argument("--labels", help="comma-separated, one per run (overlay)")
    ap.add_argument("--title")
    ap.add_argument("--budget", type=float)
    ap.add_argument("--ylabel", default="accuracy")
    ap.add_argument("--x", choices=("time", "mb"), default="time")
    a = ap.parse_args()
    if len(a.runs) == 1 and not a.labels:
        single(a.runs[0], a.out or os.path.join(a.runs[0], "plot.png"))
    else:
        overlay(a.runs, a.out or "comparison.png", a.labels.split(",") if a.labels else None,
                a.title, a.budget, a.ylabel, a.x)


if __name__ == "__main__":
    main()
