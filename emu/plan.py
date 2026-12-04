"""Machine-time estimate for a list of batches (Phase 5, final experiment plan).

  python3 -m emu.plan configs/batches/final_*.toml [--calibration calibration/<fp>.json]
                      [--overhead-s 100] [--md]

Per run: budget (emu/runlength.budget: budget_rounds x the predicted healthy round of the
cell's reference scenario on THIS host's calibration, at least budget_min_s; or the cell's
fixed max_wall_s) + a per-run overhead (container start, link set-up and verification,
collection, plots, QC; measured on the dev laptop: mean 98 s over the Phase 3/4 batches).
Re-run it on the target host after `python3 -m emu.calibrate`: the budgets scale with that
host's calibrated step times (t1) and the overhead should be re-measured from its first batch.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import tomllib

from . import batch, runlength

REPO = batch.REPO


def newest_calibration() -> str:
    cands = sorted(glob.glob(os.path.join(REPO, "calibration", "*.json")), key=os.path.getmtime)
    if not cands:
        raise SystemExit("no calibration/*.json: run python3 -m emu.calibrate first")
    return cands[-1]


def _frozen_or_placeholder(ref: str):
    """Budgets do not depend on frozen method values, which may not exist yet."""
    try:
        return _FROZEN(ref)
    except (KeyError, OSError):
        return ref


_FROZEN = batch.frozen_value


def estimate(batches: list[str], cal: dict, overhead_s: float) -> list[dict]:
    batch.frozen_value = _frozen_or_placeholder
    out = []
    for path in batches:
        with open(path, "rb") as f:
            b = tomllib.load(f)
        rows = []
        for cell in batch.expand(b):
            cfg = batch.resolve(cell, b["name"])
            bud = runlength.budget(cfg, cal)
            budget = bud["budget_s"] if bud else float(cfg.get("server", {}).get("max_wall_s", 3600))
            rows.append({"cell": cell["cell"], "seed": cell["seed"], "budget_s": budget,
                         "ref_round_s": bud["ref_round_s"] if bud else None})
        tot = sum(r["budget_s"] + overhead_s for r in rows)
        out.append({"batch": b["name"], "runs": len(rows), "budgets": sorted({r["budget_s"] for r in rows}),
                    "ref_round_s": sorted({r["ref_round_s"] for r in rows if r["ref_round_s"]}),
                    "hours": tot / 3600})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("batches", nargs="+")
    ap.add_argument("--calibration")
    ap.add_argument("--overhead-s", type=float, default=100.0)
    ap.add_argument("--md", action="store_true")
    a = ap.parse_args()
    cp = a.calibration or newest_calibration()
    with open(cp) as f:
        cal = json.load(f)
    res = estimate(a.batches, cal, a.overhead_s)
    total = sum(r["hours"] for r in res)
    print(f"calibration {os.path.relpath(cp, REPO)} (t_ref_ms {cal.get('t_ref_ms')}), overhead {a.overhead_s:g} s/run")
    print("| batch | runs | budget per run (s) | reference round (s) | machine time (h) |")
    print("|---|---|---|---|---|")
    for r in res:
        print(f"| {r['batch']} | {r['runs']} | {', '.join(f'{b:g}' for b in r['budgets'])} | "
              f"{', '.join(f'{x:.1f}' for x in r['ref_round_s'])} | {r['hours']:.1f} |")
    print(f"| **total** | {sum(r['runs'] for r in res)} | | | **{total:.1f}** |")


if __name__ == "__main__":
    main()
