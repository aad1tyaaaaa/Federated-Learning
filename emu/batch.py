"""Batch runner: a list of (config, seed) cells, run one at a time in a seeded random order.

  python3 -m emu.batch configs/batches/<name>.toml [--accept-warnings] [--dry-run]
  python3 -m emu.batch configs/batches/<name>.toml --report     # table + plots only

Batch file:
    name = "p3_tuning"          # -> results/batches/<name>/
    order_seed = 0              # shuffles the cell order (fixed per batch, so a resume
                                # continues the same order)
    [[cells]]
    id = "fedprox_mu0.01"       # unique within the batch
    config = "configs/p3_base.toml"
    seeds = [0]                 # one cell per seed
    group = "alpha0.1"          # optional: rows/plots are grouped by this
    [cells.set]                 # optional overrides, dotted paths into the config
    "strategy.name" = "fedprox"
    "strategy.mu" = "@frozen:fedprox.mu"   # value from configs/frozen.toml (emu/freeze.py)

One run at a time (memory on the dev laptop; also keeps runs from competing for CPU).
Randomized order spreads slow drift of the host (thermal state, background load) over the
cells instead of confounding it with one method.

Resumable: a cell whose ledger row is `done` and whose summary.json exists is skipped. A row
left `running` by an interrupted batch becomes `interrupted`; failed and interrupted rows
stay in the ledger and the cell is tried again (a new attempt row).

Ledger (results/batches/<name>/ledger.csv), one row per attempt: cell, seed, attempt,
status, run_id, eval_set, final_val_acc / final_test_acc, acc_time_area, time_to_target_s,
wall_s, stop_reason, versions, bytes_down/up (incl. method extras), started, finished, error.
"""
from __future__ import annotations

import argparse
import copy
import csv
import datetime as dt
import json
import os
import random
import subprocess
import sys
import tomllib
import traceback
from types import SimpleNamespace

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = ["cell", "group", "seed", "attempt", "status", "run_id", "label", "strategy", "eval_set",
          "final_val_acc", "final_test_acc", "acc_time_area", "time_budget_s", "time_to_target_s",
          "wall_s", "stop_reason", "versions", "accepted", "bytes_down_mb", "bytes_up_mb",
          "extra_down_mb", "extra_up_mb", "started", "finished", "error"]


def set_path(cfg: dict, dotted: str, value) -> None:
    keys = dotted.split(".")
    d = cfg
    for k in keys[:-1]:
        d = d.setdefault(k, {})
    d[keys[-1]] = value


def expand(batch: dict) -> list[dict]:
    """Cells x seeds, shuffled with order_seed."""
    ids = [c["id"] for c in batch["cells"]]
    if len(ids) != len(set(ids)):
        raise ValueError("cell ids must be unique")
    out = []
    for c in batch["cells"]:
        for s in c.get("seeds", [0]):
            out.append({"cell": c["id"], "group": c.get("group", ""), "seed": int(s),
                        "config": c["config"], "set": c.get("set", {})})
    random.Random(int(batch.get("order_seed", 0))).shuffle(out)
    return out


def frozen_value(ref: str):
    """"@frozen:fedprox.mu" -> the value in configs/frozen.toml."""
    with open(os.path.join(REPO, "configs", "frozen.toml"), "rb") as f:
        d = tomllib.load(f)
    for k in ref.split(":", 1)[1].split("."):
        d = d[k]
    return d


def resolve(cell: dict, batch_name: str) -> dict:
    with open(os.path.join(REPO, cell["config"]), "rb") as f:
        cfg = tomllib.load(f)
    cfg = copy.deepcopy(cfg)
    for k, v in cell["set"].items():
        if isinstance(v, str) and v.startswith("@frozen:"):
            v = frozen_value(v)
        set_path(cfg, k, v)
    cfg["name"] = f"{batch_name}_{cell['cell']}"
    cfg["seed"] = cell["seed"]
    return cfg


def read_ledger(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def write_ledger(path: str, rows: list[dict]) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    os.replace(tmp, path)


def is_done(rows: list[dict], cell: dict) -> bool:
    for r in rows:
        if r["cell"] == cell["cell"] and int(r["seed"]) == cell["seed"] and r["status"] == "done":
            if os.path.exists(os.path.join(REPO, "results", r["run_id"], "summary.json")):
                return True
    return False


def summarize(run_id: str) -> dict:
    p = os.path.join(REPO, "results", run_id, "summary.json")
    with open(p) as f:
        s = json.load(f)
    m = s.get("metrics") or {}
    tr = s.get("traffic") or {}
    es = s.get("eval_set")
    tt = (m.get("time_to_target") or {})
    acc = s.get("final_accuracy")
    return {"strategy": (s.get("strategy") or {}).get("name"), "eval_set": es,
            "final_val_acc": acc if es == "val" else "", "final_test_acc": acc if es == "test" else "",
            "acc_time_area": m.get("acc_time_area"), "time_budget_s": m.get("time_budget_s"),
            "time_to_target_s": ("censored" if tt.get("censored") else tt.get("t_s")) if tt.get("target") else "",
            "wall_s": s.get("t_end_s"), "stop_reason": s.get("stop_reason"), "versions": s.get("versions"),
            "accepted": (s.get("counters") or {}).get("accepted"),
            "bytes_down_mb": round(tr.get("bytes_down", s.get("bytes_sent", 0)) / 1e6, 1),
            "bytes_up_mb": round(tr.get("bytes_up", s.get("bytes_recv", 0)) / 1e6, 1),
            "extra_down_mb": round(tr.get("extra_down", 0) / 1e6, 1),
            "extra_up_mb": round(tr.get("extra_up", 0) / 1e6, 1)}


def now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def run_cell(cell: dict, batch_name: str, args, out_dir: str) -> tuple[str, str, str]:
    """Runs one cell in-process. Returns (status, run_id, error)."""
    from .orchestrator import Run
    cfg = resolve(cell, batch_name)
    cfg_path = os.path.join(out_dir, "cells", f"{cell['cell']}_s{cell['seed']}.json")
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    with open(cfg_path, "w") as f:
        json.dump(cfg, f, indent=1)
    run_args = SimpleNamespace(config=os.path.join(REPO, cell["config"]), seed=cell["seed"],
                               accept_warnings=args.accept_warnings, ignore_verify=False)
    try:
        r = Run(cfg, run_args)
    except Exception as e:
        return "failed", "", f"{type(e).__name__}: {e}"
    try:
        rc = r.execute()
    except Exception as e:
        traceback.print_exc()
        return "failed", r.run_id, f"{type(e).__name__}: {e}"
    if rc != 0:
        err = ""
        try:
            with open(os.path.join(r.out, "manifest.json")) as f:
                err = json.load(f).get("error") or f"exit {rc}"
        except (OSError, ValueError):
            err = f"exit {rc}"
        return "failed", r.run_id, err[:300]
    return "done", r.run_id, ""


def report(batch: dict, out_dir: str, rows: list[dict]) -> str:
    """Markdown table per group (latest done attempt per cell x seed) + plots (in docker)."""
    done = {}
    for r in rows:
        if r["status"] == "done":
            done[(r["cell"], r["seed"])] = r
    groups: dict = {}
    for r in done.values():
        groups.setdefault(r["group"], []).append(r)
    L = [f"# Batch {batch['name']}", "", f"Ledger: `ledger.csv` ({len(rows)} attempts, "
         f"{sum(r['status'] == 'done' for r in rows)} done, {sum(r['status'] != 'done' for r in rows)} "
         "failed/interrupted). Area = accuracy-vs-wall-clock area / budget (fl/metrics.py).", ""]
    plots = []
    for g in sorted(groups):
        rs = sorted(groups[g], key=lambda r: (r["cell"], int(r["seed"])))
        es = rs[0]["eval_set"]
        L += [f"## {g or 'all'}", "",
              f"| cell | seed | area | final {es} acc | time to target (s) | versions | accepted | "
              "MB down (extras) | MB up (extras) | wall s | run |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rs:
            acc = r["final_val_acc"] or r["final_test_acc"]
            area = f"{float(r['acc_time_area']):.4f}" if r["acc_time_area"] else ""
            L.append(f"| {r['cell']} | {r['seed']} | {area} | {float(acc):.4f} | {r['time_to_target_s']} | "
                     f"{r['versions']} | {r['accepted']} | {r['bytes_down_mb']} ({r['extra_down_mb']}) | "
                     f"{r['bytes_up_mb']} ({r['extra_up_mb']}) | {r['wall_s']} | `{r['run_id']}` |")
        L.append("")
        png = f"plot_{g or 'all'}.png".replace(" ", "_")
        plots.append((png, rs, g, es))
        L += [f"![{g}]({png})", ""]
    out = os.path.join(out_dir, "report.md")
    with open(out, "w") as f:
        f.write("\n".join(L) + "\n")
    image = batch.get("image", "fl6g-torch:p1")
    for png, rs, g, es in plots:
        runs = [f"/results/{r['run_id']}" for r in rs]
        labels = ",".join(f"{r['cell']} s{r['seed']}" for r in rs)
        budget = rs[0]["time_budget_s"]
        cmd = ["docker", "run", "--rm", "-v", f"{REPO}:/app:ro", "-v", f"{REPO}/results:/results",
               "-w", "/app", image, "python", "-m", "fl.plot", *runs, "--labels", labels,
               "--out", f"/results/batches/{batch['name']}/{png}",
               "--title", f"{batch['name']} {g}".strip(), "--ylabel", f"accuracy ({es})"]
        if budget:
            cmd += ["--budget", str(budget)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"plot {png} failed: {r.stderr[-300:]}", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("batch")
    ap.add_argument("--accept-warnings", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print the order and what would be skipped")
    ap.add_argument("--report", action="store_true", help="only (re)write report.md and plots")
    a = ap.parse_args()
    with open(a.batch, "rb") as f:
        batch = tomllib.load(f)
    out_dir = os.path.join(REPO, "results", "batches", batch["name"])
    os.makedirs(out_dir, exist_ok=True)
    with open(a.batch, "rb") as src, open(os.path.join(out_dir, "batch.toml"), "wb") as dst:
        dst.write(src.read())
    ledger = os.path.join(out_dir, "ledger.csv")
    rows = read_ledger(ledger)
    for r in rows:
        if r["status"] == "running":
            r["status"], r["error"] = "interrupted", r.get("error") or "batch stopped during this run"
    write_ledger(ledger, rows)
    cells = expand(batch)
    if a.report:
        print(report(batch, out_dir, rows))
        return
    todo = [c for c in cells if not is_done(rows, c)]
    print(f"[{now()}] batch {batch['name']}: {len(cells)} cells, {len(cells) - len(todo)} done, "
          f"{len(todo)} to run; order: {[(c['cell'], c['seed']) for c in todo]}", flush=True)
    if a.dry_run:
        return
    for i, c in enumerate(todo):
        attempt = 1 + sum(r["cell"] == c["cell"] and int(r["seed"]) == c["seed"] for r in rows)
        row = {"cell": c["cell"], "group": c["group"], "seed": c["seed"], "attempt": attempt,
               "status": "running", "started": now()}
        rows.append(row)
        write_ledger(ledger, rows)
        print(f"[{now()}] ({i + 1}/{len(todo)}) {c['cell']} seed {c['seed']} attempt {attempt}", flush=True)
        status, run_id, err = run_cell(c, batch["name"], a, out_dir)
        row.update(status=status, run_id=run_id, error=err, finished=now())
        if run_id:
            try:
                with open(os.path.join(REPO, "results", run_id, "manifest.json")) as f:
                    row["label"] = json.load(f).get("label")
            except (OSError, ValueError):
                pass
        if status == "done":
            try:
                row.update(summarize(run_id))
            except (OSError, ValueError, KeyError) as e:
                row.update(status="failed", error=f"summary unreadable: {e}")
        write_ledger(ledger, rows)
        print(f"[{now()}]   -> {row['status']} {run_id} area={row.get('acc_time_area')} "
              f"final={row.get('final_val_acc') or row.get('final_test_acc')} {err}", flush=True)
    print(report(batch, out_dir, rows), flush=True)
    sys.exit(1 if any(not is_done(rows, c) for c in cells) else 0)


if __name__ == "__main__":
    main()
