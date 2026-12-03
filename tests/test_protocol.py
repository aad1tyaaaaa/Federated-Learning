import asyncio
import socket
import unittest

import numpy as np

from fl import protocol as P


class TestEncodeDecode(unittest.TestCase):
    def test_roundtrip(self):
        t = {"a": np.arange(12, dtype=np.float32).reshape(3, 4), "b": np.array([1, 2], np.int64),
             "empty": np.zeros((0, 5), np.float32)}
        frame = P.encode({"type": "X", "n": 3}, t)
        h, out = P.decode_body(frame[4:])
        self.assertEqual(h, {"type": "X", "n": 3})
        self.assertEqual(list(out), ["a", "b", "empty"])
        for k in t:
            np.testing.assert_array_equal(out[k], t[k])
            self.assertEqual(out[k].dtype, t[k].dtype)

    def test_non_contiguous_input(self):
        a = np.arange(20, dtype=np.float32).reshape(4, 5).T
        _, out = P.decode_body(P.encode({}, {"a": a})[4:])
        np.testing.assert_array_equal(out["a"], a)

    def test_rejects_object_dtype(self):
        with self.assertRaises(P.ProtocolError):
            P.encode({}, {"x": np.array([object()])})

    def test_rejects_trailing_and_truncated(self):
        body = P.encode({}, {"a": np.ones(4, np.float32)})[4:]
        with self.assertRaises(P.ProtocolError):
            P.decode_body(body + b"x")
        with self.assertRaises(P.ProtocolError):
            P.decode_body(body[:-1])


class TestStream(unittest.IsolatedAsyncioTestCase):
    async def test_over_socket(self):
        a, b = socket.socketpair()
        r1, w1 = await asyncio.open_connection(sock=a)
        r2, w2 = await asyncio.open_connection(sock=b)
        big = {"w": np.random.default_rng(0).standard_normal((1000, 1000)).astype(np.float32)}
        # send and receive concurrently: a 4 MB frame does not fit in the socket buffer
        sent, (h, t, n) = await asyncio.gather(P.send(w1, {"type": P.TASK}, big), P.recv(r2))
        self.assertEqual(n, sent)
        self.assertEqual(h["type"], P.TASK)
        np.testing.assert_array_equal(t["w"], big["w"])
        w1.close(); w2.close()

    async def test_oversized_length_prefix(self):
        a, b = socket.socketpair()
        _, w1 = await asyncio.open_connection(sock=a)
        r2, w2 = await asyncio.open_connection(sock=b)
        w1.write((P.MAX_FRAME + 1).to_bytes(4, "big"))
        await w1.drain()
        with self.assertRaises(P.ProtocolError):
            await P.recv(r2)
        w1.close(); w2.close()


if __name__ == "__main__":
    unittest.main()
