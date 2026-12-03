"""FL client: connect, wait for TASKs, train locally, send UPDATEs. Reconnects after
pauses, kills or network loss.

  python -m fl.client --server fl6g-server:7000 --cid 0 \
      --shard /data/shards/fmnist_K4_a0.5_s0/client_0.npz --model mcmahan_cnn
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time

import torch

from . import protocol as P
from .data import load_shard
from .models import build_model, get_weights, set_weights
from .train import local_train


def log(**fields):
    print(json.dumps({"t_unix": round(time.time(), 3), **fields}), flush=True)


def cgroup_usage() -> dict:
    """This container's own peak memory and CPU throttling, read at exit."""
    out = {}
    try:
        with open("/sys/fs/cgroup/memory.peak") as f:
            out["memory_peak_mb"] = round(int(f.read()) / 2**20, 1)
        with open("/sys/fs/cgroup/cpu.stat") as f:
            st = dict(l.split() for l in f)
        out.update(cpu_usage_s=round(int(st["usage_usec"]) / 1e6, 2),
                   nr_throttled=int(st.get("nr_throttled", 0)),
                   throttled_s=round(int(st.get("throttled_usec", 0)) / 1e6, 2))
    except (OSError, KeyError, ValueError):
        pass
    return out


async def run_client(server: str, cid: int, shard: str, model_name: str,
                     retry_s: float = 1.0, max_retry_s: float = 10.0) -> None:
    x, y = load_shard(shard)
    model = build_model(model_name, 0)
    host, port = server.rsplit(":", 1)
    log(ev="init", cid=cid, n_samples=len(x), threads=torch.get_num_threads())
    delay = retry_s
    while True:
        try:
            reader, writer = await asyncio.open_connection(host, int(port))
        except OSError as e:
            log(ev="connect_failed", error=type(e).__name__, retry_in=delay)
            await asyncio.sleep(delay)
            delay = min(delay * 2, max_retry_s)
            continue
        delay = retry_s
        try:
            await P.send(writer, {"type": P.HELLO, "cid": cid, "n_samples": int(len(x))})
            log(ev="connected")
            while True:
                header, tensors, _ = await P.recv(reader)
                kind = header.get("type")
                if kind == P.TASK:
                    set_weights(model, tensors)
                    stats = await asyncio.to_thread(local_train, model, x, y, header["config"], header["seed"])
                    await P.send(writer, {"type": P.UPDATE, "task_id": header["task_id"],
                                          "base_version": header["version"], "round": header["round"],
                                          "n_samples": int(len(x)), **stats}, get_weights(model))
                    log(ev="update_sent", task=header["task_id"], round=header["round"], **stats)
                elif kind == P.BYE:
                    log(ev="bye", reason=header.get("reason"), **cgroup_usage())
                    writer.close()
                    return
                elif kind in (P.ACK, P.REJECT):
                    log(ev=kind.lower(), task=header.get("task_id"), reason=header.get("reason"))
        except (asyncio.IncompleteReadError, ConnectionError, OSError, P.ProtocolError) as e:
            log(ev="disconnected", error=type(e).__name__, retry_in=delay)
            writer.close()
            await asyncio.sleep(delay)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--cid", type=int, required=True)
    ap.add_argument("--shard", required=True)
    ap.add_argument("--model", default="mcmahan_cnn")
    ap.add_argument("--threads", type=int, default=1)
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    asyncio.run(run_client(a.server, a.cid, a.shard, a.model))


if __name__ == "__main__":
    main()
