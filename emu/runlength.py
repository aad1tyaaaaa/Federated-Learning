"""Run-length model for synchronous FedAvg on the testbed (Phase 2, 2g).

Per round, client k (selected, healthy) takes

    T_k = D_k + K * t_k + U_k + o
    D_k = B / R_down,k + h_k * RTT_k            (download of the global model)
    U_k = B / R_up,k   + h_k * RTT_k            (upload of the local model)

and the round takes  T_round = max_k T_k + a  (a = aggregation, measured ~0.05 s).

    B        model bytes on the wire (6.65 MB for the McMahan CNN, fp32)
    K        local steps per round
    t_k      calibrated per-step time of client k = slowdown_k * t_1 (t_1: fastest client,
             from calibration/<fingerprint>.json, all clients busy)
    R        effective TCP goodput: min(0.95 * tbf rate, Mathis bound 1.22*MSS/(RTT*sqrt(p)))
             for loss p > 0; an unshaped bridge counts as R_lan
    h_k      slow-start round trips: the connection is idle between tasks, so Linux
             restarts slow start (tcp_slow_start_after_idle=1): ~log2(BDP / (10*MSS)) + 1
    o        per-task fixed overhead (framing, (de)serialisation, set_weights, wake-ups),
             fitted from the timing breakdown of a run

40-round wall clock ~= 40 * T_round + start-up. Evaluation runs in a server thread off the
critical path. With fixed K, compute scales with the slowest client's slowdown, so
T_round ~ K * s_max * t_1 + 2 B / R_slowest-link + o.
"""
from __future__ import annotations

import math

MSS = 1448
R_LAN_MBIT = 2000.0
OVERHEAD_S = 0.1  # fitted: turnaround - (download + compute + upload) = 0.03-0.06 s per task (Phase 2 runs)
AGG_S = 0.05


def goodput_mbit(rate_mbit, rtt_ms: float, loss_pct: float) -> float:
    r = 0.95 * rate_mbit if rate_mbit else R_LAN_MBIT
    if loss_pct and loss_pct > 0:
        p = loss_pct / 100.0
        mathis = 1.22 * MSS * 8 / (max(rtt_ms, 0.1) / 1e3 * math.sqrt(p)) / 1e6
        r = min(r, mathis)
    return r


def transfer_s(nbytes: int, rate_mbit, rtt_ms: float, loss_pct: float = 0.0) -> float:
    r = goodput_mbit(rate_mbit, rtt_ms, loss_pct)
    bdp = r * 1e6 / 8 * rtt_ms / 1e3
    h = math.log2(max(bdp / (10 * MSS), 1.0)) + 1
    return nbytes * 8 / (r * 1e6) + h * rtt_ms / 1e3


def predict_round(step_ms: list[float], K: int, model_bytes: int, links_: list[tuple[dict, dict]],
                  overhead_s: float = OVERHEAD_S) -> dict:
    per = []
    for t, (up, down) in zip(step_ms, links_):
        up, down = up or {}, down or {}
        rtt = float(up.get("delay_ms", 0)) + float(down.get("delay_ms", 0))
        d = transfer_s(model_bytes, down.get("rate_mbit"), rtt, down.get("loss_pct", 0))
        u = transfer_s(model_bytes, up.get("rate_mbit"), rtt, up.get("loss_pct", 0))
        c = K * t / 1e3
        per.append({"download_s": round(d, 3), "compute_s": round(c, 3), "upload_s": round(u, 3),
                    "total_s": round(d + c + u + overhead_s, 3)})
    r = max(p["total_s"] for p in per) + AGG_S
    return {"clients": per, "round_s": round(r, 3), "overhead_s": overhead_s,
            "run_40_rounds_min": round(40 * r / 60, 1)}


MODEL_BYTES = {"mcmahan_cnn": 6_653_480}


def budget(cfg: dict, cal: dict) -> dict | None:
    """Host-agnostic run budget (Phase 5): cfg["server"]["budget_rounds"] = N ->
    N x the predicted healthy FedAvg round of the reference scenario (server.budget_ref =
    {system, network, local_steps}, default the run's own), rounded up to 10 s, at least
    server.budget_min_s. Uses the host calibration `cal` (its per-preset step times).
    None when the config has no budget_rounds."""
    from . import presets
    s = cfg.get("server", {})
    n = s.get("budget_rounds")
    if not n:
        return None
    ref = dict(s.get("budget_ref") or {})
    sc = cfg.get("scenario") or {}
    sysname, net = ref.get("system", sc.get("system")), ref.get("network", sc.get("network"))
    K = int(ref.get("local_steps", cfg["strategy"].get("client", {}).get("local_steps", 50)))
    steps = cal["presets"][sysname]["step_ms"]
    links_, _ = presets.network(net, len(steps))
    pred = predict_round(steps, K, MODEL_BYTES[cfg.get("model", "mcmahan_cnn")], links_)
    b = max(math.ceil(float(n) * pred["round_s"] / 10.0) * 10.0, float(s.get("budget_min_s", 0)))
    return {"rounds": n, "ref": {"system": sysname, "network": net, "local_steps": K},
            "ref_round_s": pred["round_s"], "min_s": s.get("budget_min_s"), "budget_s": b}
