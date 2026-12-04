"""Wire protocol: length-prefixed frames carrying a JSON header plus raw tensor bytes.

Frame layout (all integers big-endian):

    uint32  frame_len                  # bytes after this field
    uint32  header_len
    bytes   header (UTF-8 JSON)        # includes "tensors": [[name, dtype, shape], ...]
    bytes   tensor data, concatenated in header order, C-contiguous

No pickle goes over the network. Tensors are numpy arrays; only the dtypes in ALLOWED_DTYPES
are accepted.
"""
from __future__ import annotations

import asyncio
import json
import struct
from typing import Mapping

import numpy as np

MAX_FRAME = 512 * 2**20  # 512 MiB hard limit against corrupt length prefixes
ALLOWED_DTYPES = {"float32", "float64", "int64", "int32", "uint8", "float16", "int8"}
_U32 = struct.Struct(">I")

# Message types. HEARTBEAT keeps idle connections observably alive: both ends send one
# when they have sent nothing for `hb_interval_s`, and drop the connection when no byte
# has arrived for `hb_timeout_s` (pause, blackhole, crash; see fl/server.py, fl/client.py).
HELLO, TASK, UPDATE, ACK, REJECT, BYE, HEARTBEAT = (
    "HELLO", "TASK", "UPDATE", "ACK", "REJECT", "BYE", "HEARTBEAT")
# State reporting (Phase 5.5, ADD): the server sends PROBE {probe_id, reply_bytes} with a
# uint8 payload "p"; the client answers at once with PROBE_REPLY {probe_id, step_s} and a
# payload of reply_bytes (step_s = its last measured compute time per SGD step, or None).
# The server times the exchange; probe bytes are counted separately (traffic probe_down/up).
PROBE, PROBE_REPLY = "PROBE", "PROBE_REPLY"
CHUNK = 256 * 1024  # receive granularity: liveness is tracked per chunk, not per frame

Tensors = Mapping[str, np.ndarray]


class ProtocolError(Exception):
    pass


def encode(header: dict, tensors: Tensors | None = None) -> bytes:
    """Serialize one message to a complete frame (including the length prefix)."""
    tensors = tensors or {}
    meta, blobs = [], []
    for name, arr in tensors.items():
        arr = np.ascontiguousarray(arr)
        if arr.dtype.name not in ALLOWED_DTYPES:
            raise ProtocolError(f"dtype {arr.dtype} not allowed for {name}")
        meta.append([name, arr.dtype.name, list(arr.shape)])
        blobs.append(arr.tobytes())
    h = dict(header)
    h["tensors"] = meta
    hb = json.dumps(h, separators=(",", ":")).encode()
    body_len = 4 + len(hb) + sum(len(b) for b in blobs)
    if body_len > MAX_FRAME:
        raise ProtocolError(f"frame too large: {body_len}")
    return b"".join([_U32.pack(body_len), _U32.pack(len(hb)), hb, *blobs])


def decode_body(body: bytes) -> tuple[dict, dict[str, np.ndarray]]:
    """Inverse of encode() for the bytes after the frame length prefix."""
    if len(body) < 4:
        raise ProtocolError("short frame")
    (hlen,) = _U32.unpack_from(body, 0)
    if 4 + hlen > len(body):
        raise ProtocolError("header length exceeds frame")
    header = json.loads(body[4 : 4 + hlen])
    off = 4 + hlen
    tensors: dict[str, np.ndarray] = {}
    for name, dtype, shape in header.pop("tensors", []):
        if dtype not in ALLOWED_DTYPES:
            raise ProtocolError(f"dtype {dtype} not allowed")
        dt = np.dtype(dtype)
        n = int(np.prod(shape, dtype=np.int64)) * dt.itemsize
        if off + n > len(body):
            raise ProtocolError(f"tensor {name} exceeds frame")
        tensors[name] = np.frombuffer(body, dtype=dt, count=n // dt.itemsize, offset=off).reshape(shape).copy()
        off += n
    if off != len(body):
        raise ProtocolError(f"{len(body) - off} trailing bytes")
    return header, tensors


async def send(writer: asyncio.StreamWriter, header: dict, tensors: Tensors | None = None) -> int:
    """Send one message; returns the number of bytes written (for traffic accounting)."""
    frame = encode(header, tensors)
    writer.write(frame)
    await writer.drain()
    return len(frame)


async def recv(reader: asyncio.StreamReader, on_progress=None) -> tuple[dict, dict[str, np.ndarray], int]:
    """Receive one message. Raises asyncio.IncompleteReadError on EOF.

    `on_progress()` is called after every chunk, so a watchdog can tell a slow transfer
    (bytes still arriving) from a dead link (nothing arriving).
    """
    (n,) = _U32.unpack(await reader.readexactly(4))
    if on_progress:
        on_progress()
    if n > MAX_FRAME:
        raise ProtocolError(f"frame length {n} exceeds limit")
    if on_progress is None:
        body = await reader.readexactly(n)
    else:
        parts, left = [], n
        while left:
            part = await reader.readexactly(min(CHUNK, left))
            parts.append(part)
            left -= len(part)
            on_progress()
        body = b"".join(parts)
    header, tensors = decode_body(body)
    return header, tensors, n + 4


def split_extras(tensors: dict) -> tuple[dict, dict]:
    """{"w": .., "tag/w": ..} -> (weights, {tag: {w: ..}}) (extra tensors are named "<tag>/<param>", see fl/strategies/base.py)."""
    weights, extras = {}, {}
    for k, v in tensors.items():
        if "/" in k:
            tag, name = k.split("/", 1)
            extras.setdefault(tag, {})[name] = v
        else:
            weights[k] = v
    return weights, extras


def join_extras(extras: dict) -> dict:
    return {f"{tag}/{k}": v for tag, e in extras.items() for k, v in e.items()}
