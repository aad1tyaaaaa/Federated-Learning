"""Per-outage recovery and tasks lost to outages, from a run's events.jsonl (Phase 5).

  python3 -m emu.outages results/<run_id> [...]        # markdown table per run

For each disconnect of a client (a `leave` event while training runs):
  down_s        leave -> the client's next `join` (rejoin)
  recovery_s    rejoin -> the client's next accepted update (any task: a re-sent update of
                the cancelled task counts), None if none before the run ended
  resend        how the re-sent update of the cancelled task was judged (accepted /
                rejected:<reason> / none)
Per client:
  tasks         tasks dispatched to the client
  lost          tasks cancelled by a disconnect (or a failed send) whose update was never
                accepted, plus tasks whose re-sent update was rejected; strategy-initiated
                cancellations (SAFA's forced sync) are not outages and are not counted
  lost_frac     lost / tasks
"""
from __future__ import annotations

import json
import os
import sys

STRATEGY_CANCEL = {"deprecated"}


def load(run: str) -> list[dict]:
    with open(os.path.join(run, "events.jsonl")) as f:
        return [json.loads(l) for l in f]


def analyze(run: str) -> dict:
    ev = [e for e in load(run) if e.get("t") is not None]
    accepted = [(e["t"], e["cid"], e["task"]) for e in ev if e["ev"] == "update_accepted"]
    acc_tasks = {t for _, _, t in accepted}
    t_stop = next((e["t"] for e in ev if e["ev"] == "stop"), float("inf"))
    outages = []
    for i, e in enumerate(ev):
        if e["ev"] != "leave" or e["t"] >= t_stop:   # the end-of-run BYE/close is not an outage
            continue
        cid, t0 = e["cid"], e["t"]
        join = next((x for x in ev[i + 1:] if x["ev"] == "join" and x["cid"] == cid), None)
        cancelled = [x["task"] for x in ev[i + 1:i + 20] if x["ev"] == "task_cancelled" and x["cid"] == cid
                     and x.get("reason") == e.get("reason")]
        rec = None
        if join is not None:
            nxt = next((t for t, c, _ in accepted if c == cid and t >= join["t"]), None)
            rec = None if nxt is None else round(nxt - join["t"], 2)
        resend = "none"
        for tid in cancelled:
            j = next((x for x in ev if x.get("task") == tid and x["ev"] in ("update_accepted", "update_rejected")), None)
            if j is not None:
                resend = "accepted" if j["ev"] == "update_accepted" else f"rejected:{j['reason']}"
        outages.append({"cid": cid, "t_leave": round(t0, 1), "reason": e.get("reason"),
                        "down_s": None if join is None else round(join["t"] - t0, 2),
                        "recovery_s": rec, "resend": resend, "cancelled_tasks": cancelled})
    per: dict = {}
    for e in ev:
        if e["ev"] == "dispatch":
            per.setdefault(e["cid"], {"tasks": 0, "lost": 0})["tasks"] += 1
    for e in ev:
        if e["ev"] == "task_cancelled" and e.get("reason") not in STRATEGY_CANCEL and e["task"] not in acc_tasks:
            per.setdefault(e["cid"], {"tasks": 0, "lost": 0})["lost"] += 1
    for d in per.values():
        d["lost_frac"] = round(d["lost"] / d["tasks"], 3) if d["tasks"] else None
    return {"run": os.path.basename(os.path.normpath(run)), "outages": outages,
            "per_client": {str(c): per[c] for c in sorted(per)}}


def markdown(results: list[dict], labels: list[str] | None = None) -> str:
    L = ["| run | client | left at (s) | reason | down (s) | recovery (s) | re-send |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(results):
        name = labels[i] if labels else r["run"]
        for o in r["outages"]:
            L.append(f"| {name} | c{o['cid']} | {o['t_leave']} | {o['reason']} | {o['down_s']} | "
                     f"{o['recovery_s'] if o['recovery_s'] is not None else 'none'} | {o['resend']} |")
    L += ["", "| run | tasks lost to outages per client (lost/tasks) |", "|---|---|"]
    for i, r in enumerate(results):
        name = labels[i] if labels else r["run"]
        L.append(f"| {name} | " + " ".join(f"c{c}: {d['lost']}/{d['tasks']}" for c, d in r["per_client"].items()) + " |")
    return "\n".join(L)


def main():
    runs = sys.argv[1:]
    print(markdown([analyze(r) for r in runs]))


if __name__ == "__main__":
    main()
