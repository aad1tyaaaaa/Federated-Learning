"""Run metrics used for every comparison from Phase 3 on (written to summary.json).

  acc_time_area      area under accuracy-vs-wall-clock over [0, budget], divided by the
                     budget (a number in [0, 1]). Accuracy is a step function: the accuracy of
                     the newest evaluated version committed at or before t. A run that ends
                     before the budget holds its last accuracy until the budget. The budget
                     is fixed per comparison (`time_budget_s`, default max_wall_s), so a method
                     that learns faster in wall-clock time gets a larger area.
  time_to_target     first commit time whose evaluated accuracy >= target; None and
                     censored=True if never reached within the run.
  achieved_slowdown  per client: median in-run ms per local step (compute_s / n_steps of
                     accepted tasks), and that divided by the median of the clients whose
                     target slowdown is 1 (or by the fastest client). A measured covariate:
                     quotas stay fixed from calibration (planner decision, Phase 3).
"""
from __future__ import annotations

import statistics
from typing import Optional


def acc_time_area(rows: list[dict], budget_s: float) -> Optional[float]:
    pts = sorted((float(r["t_commit_s"]), float(r["accuracy"])) for r in rows
                 if r.get("accuracy") is not None and r.get("t_commit_s") is not None)
    if not pts or budget_s <= 0:
        return None
    if pts[0][0] > 0:
        pts = [(0.0, 0.0)] + pts  # nothing evaluated yet (v0 is evaluated at t=0 in practice)
    area, (t_prev, a_prev) = 0.0, pts[0]
    for t, a in pts[1:]:
        t = min(t, budget_s)
        area += a_prev * (t - t_prev)
        t_prev, a_prev = t, a
        if t >= budget_s:
            break
    area += a_prev * max(budget_s - t_prev, 0.0)
    return area / budget_s


def time_to_target(rows: list[dict], target: Optional[float]) -> dict:
    if target is None:
        return {"target": None, "t_s": None, "censored": None}
    for r in sorted(rows, key=lambda r: float(r["t_commit_s"])):
        if r.get("accuracy") is not None and float(r["accuracy"]) >= target:
            return {"target": target, "t_s": float(r["t_commit_s"]), "version": r.get("version"),
                    "censored": False}
    return {"target": target, "t_s": None, "censored": True}


def achieved_slowdown(timing_rows: list[dict], target: Optional[dict] = None) -> dict:
    per: dict = {}
    for r in timing_rows:
        if r.get("compute_s") and r.get("n_steps"):
            per.setdefault(int(r["cid"]), []).append(1e3 * float(r["compute_s"]) / int(r["n_steps"]))
    if not per:
        return {}
    ms = {c: statistics.median(v) for c, v in per.items()}
    target = {int(k): float(v) for k, v in (target or {}).items()}
    ones = [ms[c] for c in ms if target.get(c) == 1.0]
    ref = statistics.median(ones) if ones else min(ms.values())
    return {str(c): {"step_ms": round(ms[c], 2), "achieved": round(ms[c] / ref, 3),
                     "target": target.get(c), "n_tasks": len(per[c])} for c in sorted(ms)}
