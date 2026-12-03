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


def read_events(run):
    with open(os.path.join(run, "events.jsonl")) as f:
        return [json.loads(l) for l in f]


def label(run):
    try:
        s = json.load(open(os.path.join(run, "summary.json")))
        return f"{s['strategy']['name']}: {s['run_id']}"
    except (OSError, KeyError, ValueError):
        return os.path.basename(os.path.normpath(run))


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
    ax[2].set(xlabel="wall-clock time (s)", ylabel="client", title="tasks: blue=accepted, red=rejected, "
              "orange=expired, grey=cancelled; lines=commits")
    ax[2].invert_yaxis()
    fig.tight_layout()
    fig.savefig(out, dpi=110)


def overlay(runs, out):
    fig, ax = plt.subplots(figsize=(9, 5))
    for r in runs:
        t, _, acc = read_eval(r)
        ax.plot(t, acc, marker="o", ms=3, label=label(r))
    ax.set(xlabel="wall-clock time since start (s)", ylabel="test accuracy")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out, dpi=110)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out")
    a = ap.parse_args()
    if len(a.runs) == 1:
        single(a.runs[0], a.out or os.path.join(a.runs[0], "plot.png"))
    else:
        overlay(a.runs, a.out or "comparison.png")


if __name__ == "__main__":
    main()
