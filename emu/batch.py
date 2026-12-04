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

Host interference: a finished run whose non-experiment host processes used more than
`max_host_cpu` cores on average (batch file, default 1.0; manifest.host_interference from
emu/hostload.py; an idle dev-laptop desktop uses ~0.6) is marked `invalid` and run again,
up to `max_attempts` (default 3) attempts per cell. `--invalidate CELL[:SEED]=REASON` marks
the latest done attempt of a cell invalid by hand (e.g. runs from before the sampler
existed, judged by their inflated compute times). Invalid rows stay in the ledger.

Slow-round QC (automatic, every done row, column `qc`): reference = the run's own 25th
percentile round time (its clean part; a target host has no known clean time), and the
cell is flagged `host-disturbed` when more than `qc_slow_pct` (default 10 %) of the rounds
after the first take longer than 1.07x the reference. Asynchronous runs (no rounds): every
accepted task's turnaround divided by its client's own p25 turnaround (first task of each
client skipped), flagged when > qc_slow_pct of tasks exceed 1.25x. Flagged rows stay `done`: the flag
tells the reader to rerun or discount them (DEV runs are not rerun; planner, Phase 3).
With `qc_rerun_once = true` in the batch file (all final batches; planner, Phase 5.5) a
flagged run is marked `qc_flagged` and its cell rerun ONCE; if the rerun is flagged again it
is kept (`done`, qc "... (kept: flagged again after one rerun)") and reported. Never more
than one QC rerun per cell; `qc_flagged` rows do not count towards `max_attempts`, which
bounds the other failures (link verification, host interference > max_host_cpu).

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
          "mb_to_target", "wall_s", "stop_reason", "versions", "accepted", "bytes_down_mb", "bytes_up_mb",
          "extra_down_mb", "extra_up_mb", "probe_mb", "accepted_by_client", "staleness_mean", "staleness_p95",
          "staleness_max", "host_cpu_other", "slow_rounds", "qc", "started", "finished", "error"]
SLOW_FACTOR = 1.07
# Asynchronous runs: per-task turnaround is noisier than a synchronous round (one client,
# one task; on a host where the server's eval thread shares a client's physical core it
# varies 10-40 % with an idle host), so the per-task factor is looser (Phase 4 decision).
SLOW_FACTOR_TASK = 1.25


def qc(run_id: str, slow_pct: float = 10.0) -> dict:
    """Slow-round check from events.jsonl (see module doc). Synchronous methods: commit
    round_s. Asynchronous methods have no rounds: each accepted update's turnaround (task
    dispatch -> update received, the per-client analogue of a round) divided by that
    client's own p25 turnaround, pooled over clients (Phase 4)."""
    p = os.path.join(REPO, "results", run_id, "events.jsonl")
    try:
        with open(p) as f:
            evs = [json.loads(l) for l in f if '"ev": "commit"' in l or '"ev": "update_accepted"' in l]
    except OSError:
        return {}
    if dynamic_run(run_id):
        return qc_compute(evs, slow_pct)
    rs = [e.get("round_s") for e in evs if e["ev"] == "commit"]
    rs = [r for r in rs[1:] if r]  # the first round includes start-up
    unit = "rounds"
    if len(rs) < 5:
        per: dict = {}
        for e in evs:
            if e["ev"] == "update_accepted" and e.get("turnaround_s"):
                per.setdefault(e["cid"], []).append(float(e["turnaround_s"]))
        rs, by_client = [], {}
        for c, v in sorted(per.items()):
            v = v[1:]  # first task includes start-up
            if len(v) >= 4:
                ref_c = sorted(v)[len(v) // 4]
                rs += [x / ref_c for x in v]
                by_client[c] = sum(x / ref_c > SLOW_FACTOR_TASK for x in v)
        if len(rs) < 5:
            return {}
        unit = "tasks"
    ref = sorted(rs)[len(rs) // 4] if unit == "rounds" else 1.0  # tasks: already / own p25
    factor = SLOW_FACTOR if unit == "rounds" else SLOW_FACTOR_TASK
    slow = sum(r > factor * ref for r in rs)
    pct = 100.0 * slow / len(rs)
    what = f"{ref:.1f} s" if unit == "rounds" else "per-client p25 turnaround"
    if unit == "tasks":   # which clients: one client alone points at placement, not the host
        what += " (" + " ".join(f"c{c}:{n}" for c, n in by_client.items() if n) + ")"
    return {"slow_rounds": f"{slow}/{len(rs)}" + ("" if unit == "rounds" else " tasks"),
            "qc": (f"host-disturbed: {slow}/{len(rs)} {unit} > {factor}x {what}" if pct > slow_pct else "ok")}


DYNAMIC_ROUND_METHODS = {"safa", "add"}


def dynamic_run(run_id: str) -> bool:
    """Round/task times vary by design: network dynamics (moderate/harsh links, outages)
    or methods whose round length changes every round (SAFA's quota/T_lim, ADD's deadline)."""
    try:
        with open(os.path.join(REPO, "results", run_id, "manifest.json")) as f:
            man = json.load(f)
    except (OSError, ValueError):
        return False
    sc = man.get("scenario") or {}
    try:
        with open(os.path.join(REPO, "results", run_id, "summary.json")) as f:
            strat = (json.load(f).get("strategy") or {}).get("name")
    except (OSError, ValueError):
        strat = None
    return sc.get("network", "stable") != "stable" or strat in DYNAMIC_ROUND_METHODS


def qc_compute(evs: list, slow_pct: float) -> dict:
    """Phase 5 QC for dynamic runs: per accepted task, compute time per local step (client
    side, excludes the network and any waiting) divided by that client's own p25; flagged
    when > slow_pct % exceed SLOW_FACTOR_TASK. Host interference slows computation; link
    dynamics and round rules do not."""
    per: dict = {}
    for e in evs:
        if e["ev"] == "update_accepted" and e.get("compute_s") and e.get("n_steps"):
            per.setdefault(e["cid"], []).append(float(e["compute_s"]) / int(e["n_steps"]))
    rs, by_client = [], {}
    for c, v in sorted(per.items()):
        v = v[1:]
        if len(v) >= 4:
            ref = sorted(v)[len(v) // 4]
            rs += [x / ref for x in v]
            by_client[c] = sum(x / ref > SLOW_FACTOR_TASK for x in v)
    if len(rs) < 5:
        return {}
    slow = sum(r > SLOW_FACTOR_TASK for r in rs)
    pct = 100.0 * slow / len(rs)
    what = "per-client p25 compute/step (" + " ".join(f"c{c}:{n}" for c, n in by_client.items() if n) + ")"
    return {"slow_rounds": f"{slow}/{len(rs)} tasks (compute)",
            "qc": (f"host-disturbed: {slow}/{len(rs)} tasks > {SLOW_FACTOR_TASK}x {what}" if pct > slow_pct else "ok")}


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
            "mb_to_target": ("censored" if (m.get("mb_to_target") or {}).get("censored")
                             else (m.get("mb_to_target") or {}).get("mb", "")) if tt.get("target") else "",
            "wall_s": s.get("t_end_s"), "stop_reason": s.get("stop_reason"), "versions": s.get("versions"),
            "accepted": (s.get("counters") or {}).get("accepted"),
            "bytes_down_mb": round(tr.get("bytes_down", s.get("bytes_sent", 0)) / 1e6, 1),
            "bytes_up_mb": round(tr.get("bytes_up", s.get("bytes_recv", 0)) / 1e6, 1),
            "extra_down_mb": round(tr.get("extra_down", 0) / 1e6, 1),
            "extra_up_mb": round(tr.get("extra_up", 0) / 1e6, 1),
            "probe_mb": round((tr.get("probe_down", 0) + tr.get("probe_up", 0)) / 1e6, 2),
            "accepted_by_client": " ".join(f"c{c}:{n}" for c, n in (m.get("accepted_by_client") or {}).items()),
            "staleness_mean": (m.get("staleness") or {}).get("mean", ""),
            "staleness_p95": (m.get("staleness") or {}).get("p95", ""),
            "staleness_max": (m.get("staleness") or {}).get("max", "")}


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
              f"| cell | seed | area | final {es} acc | time to target (s) | MB to target | versions | accepted | "
              "accepted per client | staleness mean/p95/max | "
              "MB down (extras) | MB up (extras) | probe MB | wall s | QC | run |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rs:
            acc = r["final_val_acc"] or r["final_test_acc"]
            area = f"{float(r['acc_time_area']):.4f}" if r["acc_time_area"] else ""
            L.append(f"| {r['cell']} | {r['seed']} | {area} | {float(acc):.4f} | {r['time_to_target_s']} | "
                     f"{r.get('mb_to_target', '')} | "
                     f"{r['versions']} | {r['accepted']} | {r.get('accepted_by_client', '')} | "
                     f"{r.get('staleness_mean', '')}/{r.get('staleness_p95', '')}/{r.get('staleness_max', '')} | "
                     f"{r['bytes_down_mb']} ({r['extra_down_mb']}) | "
                     f"{r['bytes_up_mb']} ({r['extra_up_mb']}) | {r.get('probe_mb') or 0} | {r['wall_s']} | {r.get('qc', '')} | `{r['run_id']}` |")
        L.append("")
        try:
            from . import outages
            res = [outages.analyze(os.path.join(REPO, "results", r["run_id"])) for r in rs]
            if any(x["outages"] for x in res):
                L += ["Outages (emu/outages.py): recovery = rejoin -> the client's next accepted update.", "",
                      outages.markdown(res, [f"{r['cell']} s{r['seed']}" for r in rs]), ""]
        except (OSError, ValueError, KeyError) as e:
            L += [f"(outage analysis failed: {e})", ""]
        png = f"plot_{g or 'all'}.png".replace(" ", "_")
        plots.append((png, rs, g, es))
        L += [f"![{g}]({png})", "", f"Accuracy vs cumulative traffic (MB down + up, all clients):", "",
              f"![{g} MB]({png[:-4]}_mb.png)", ""]
    out = os.path.join(out_dir, "report.md")
    with open(out, "w") as f:
        f.write("\n".join(L) + "\n")
    image = batch.get("image", "fl6g-torch:p1")
    for png, rs, g, es in plots:
        runs = [f"/results/{r['run_id']}" for r in rs]
        labels = ",".join(f"{r['cell']} s{r['seed']}" for r in rs)
        budget = rs[0]["time_budget_s"]
        base = ["docker", "run", "--rm", "-v", f"{REPO}:/app:ro", "-v", f"{REPO}/results:/results",
                "-w", "/app", image, "python", "-m", "fl.plot", *runs, "--labels", labels,
                "--title", f"{batch['name']} {g}".strip(), "--ylabel", f"accuracy ({es})"]
        cmd = base + ["--out", f"/results/batches/{batch['name']}/{png}"] + (["--budget", str(budget)] if budget else [])
        cmd_mb = base + ["--out", f"/results/batches/{batch['name']}/{png[:-4]}_mb.png", "--x", "mb"]
        for c in (cmd, cmd_mb):
            r = subprocess.run(c, capture_output=True, text=True)
            if r.returncode != 0:
                print(f"plot {c[-1]} failed: {r.stderr[-300:]}", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("batch")
    ap.add_argument("--accept-warnings", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="print the order and what would be skipped")
    ap.add_argument("--report", action="store_true", help="only (re)write report.md and plots")
    ap.add_argument("--invalidate", action="append", default=[], metavar="CELL[:SEED]=REASON",
                    help="mark the latest done attempt of a cell invalid (kept in the ledger), then run it again")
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
    for r in rows:
        if r["status"] == "done" and r.get("run_id"):
            kept = "(kept:" in (r.get("qc") or "")
            r.update(qc(r["run_id"], float(batch.get("qc_slow_pct", 10.0))))
            if kept and r["qc"].startswith("host-disturbed"):
                r["qc"] = f"{r['qc']} (kept: flagged again after one rerun)"
    for spec in a.invalidate:
        key, _, reason = spec.partition("=")
        cell, _, seed = key.partition(":")
        done_rows = [r for r in rows if r["cell"] == cell and r["status"] == "done"
                     and (not seed or int(r["seed"]) == int(seed))]
        if not done_rows:
            raise SystemExit(f"--invalidate: no done attempt of {key}")
        done_rows[-1].update(status="invalid", error=f"invalidated: {reason or 'by hand'}")
        print(f"[{now()}] invalidated {key} attempt {done_rows[-1]['attempt']}: {reason}", flush=True)
    write_ledger(ledger, rows)
    cells = expand(batch)
    if a.report:
        print(report(batch, out_dir, rows))
        return
    max_cpu = float(batch.get("max_host_cpu", 1.0))
    max_attempts = int(batch.get("max_attempts", 3))
    qc_rerun = bool(batch.get("qc_rerun_once", False))

    def attempts(c, count_qc=True):
        return sum(r["cell"] == c["cell"] and int(r["seed"]) == c["seed"]
                   and (count_qc or r["status"] != "qc_flagged") for r in rows)

    todo = [c for c in cells if not is_done(rows, c) and attempts(c, False) < max_attempts]
    print(f"[{now()}] batch {batch['name']}: {len(cells)} cells, {sum(is_done(rows, c) for c in cells)} done, "
          f"{len(todo)} to run; order: {[(c['cell'], c['seed']) for c in todo]}", flush=True)
    if a.dry_run:
        return
    while todo:
        for i, c in enumerate(todo):
            attempt = 1 + attempts(c)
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
                        man = json.load(f)
                    row["label"] = man.get("label")
                    row["host_cpu_other"] = (man.get("host_interference") or {}).get("other_cpu_cores_mean", "")
                except (OSError, ValueError):
                    pass
            if status == "done":
                try:
                    row.update(summarize(run_id))
                except (OSError, ValueError, KeyError) as e:
                    row.update(status="failed", error=f"summary unreadable: {e}")
            if row["status"] == "done":
                row.update(qc(run_id, float(batch.get("qc_slow_pct", 10.0))))
            if row["status"] == "done" and row.get("host_cpu_other") not in ("", None) \
                    and float(row["host_cpu_other"]) > max_cpu:
                row.update(status="invalid", error=f"host interference {row['host_cpu_other']} cores > {max_cpu}")
            if row["status"] == "done" and qc_rerun and str(row.get("qc", "")).startswith("host-disturbed"):
                again = any(r is not row and r["cell"] == c["cell"] and int(r["seed"]) == c["seed"]
                            and r["status"] == "qc_flagged" for r in rows)
                if again:   # flagged again after its one rerun: keep it, flagged (planner, Phase 5.5)
                    row["qc"] = f"{row['qc']} (kept: flagged again after one rerun)"
                else:
                    row.update(status="qc_flagged", error="QC flag: rerun once")
            write_ledger(ledger, rows)
            print(f"[{now()}]   -> {row['status']} {run_id} area={row.get('acc_time_area')} "
                  f"final={row.get('final_val_acc') or row.get('final_test_acc')} {row.get('error') or ''}",
                  flush=True)
        todo = [c for c in cells if not is_done(rows, c) and attempts(c, False) < max_attempts]
        if todo:
            print(f"[{now()}] retry pass: {[(c['cell'], c['seed']) for c in todo]}", flush=True)
    print(report(batch, out_dir, rows), flush=True)
    sys.exit(1 if any(not is_done(rows, c) for c in cells) else 0)


if __name__ == "__main__":
    main()
