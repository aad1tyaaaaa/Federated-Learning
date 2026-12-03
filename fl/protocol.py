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

# Message types
HELLO, TASK, UPDATE, ACK, REJECT, BYE = "HELLO", "TASK", "UPDATE", "ACK", "REJECT", "BYE"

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


async def recv(reader: asyncio.StreamReader) -> tuple[dict, dict[str, np.ndarray], int]:
    """Receive one message. Raises asyncio.IncompleteReadError on EOF."""
    (n,) = _U32.unpack(await reader.readexactly(4))
    if n > MAX_FRAME:
        raise ProtocolError(f"frame length {n} exceeds limit")
    body = await reader.readexactly(n)
    header, tensors = decode_body(body)
    return header, tensors, n + 4
