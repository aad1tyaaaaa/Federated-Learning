import json
import unittest

from emu import links
from emu.orchestrator import ping_stats


def flat(cmds):
    return [" ".join(c) for c, _ in cmds]


class TestLinks(unittest.TestCase):
    def test_netem_plus_tbf(self):
        f = flat(links.link_cmds({"delay_ms": 50, "loss_pct": 1.0, "rate_mbit": 5, "seed": 7}, {"delay_ms": 50}))
        self.assertIn("tc qdisc replace dev eth0 root handle 1: netem limit 10000 delay 50ms loss 1.0% seed 7", f)
        self.assertIn("tc qdisc replace dev eth0 parent 1:1 handle 10: tbf rate 5mbit burst 32768 latency 400ms", f)
        self.assertIn("tc qdisc replace dev ifb0 root handle 1: netem limit 10000 delay 50ms", f)
        self.assertIn("tc qdisc del dev ifb0 parent 1:1 handle 10:", f)  # no rate: drop any tbf child

    def test_structure_is_fixed(self):
        """Every change keeps root netem 1: (no unshaped gap); only tbf may be removed."""
        for spec in ({}, {"rate_mbit": 10}, links.BLACKHOLE):
            cmds = links.link_cmds(spec, spec)
            self.assertFalse(any(c[2] == "del" and "root" in c for c, _ in cmds))
            self.assertTrue(all(may_fail for c, may_fail in cmds if c[2] == "del"))
        self.assertIn("loss 100.0%", " ".join(flat(links.link_cmds(links.BLACKHOLE, None))))

    def test_tbf_burst_scales(self):
        self.assertEqual(links.tbf_burst_bytes(5), 32768)      # floor
        self.assertEqual(links.tbf_burst_bytes(100), 312500)   # 25 ms of traffic

    def test_jitter(self):
        self.assertIn("delay 20ms 5ms distribution normal", flat(links.link_cmds({"delay_ms": 20, "jitter_ms": 5}, None))[0])

    def test_readback(self):
        js = json.dumps([{"kind": "netem", "handle": "1:", "options": {"limit": 10000,
                          "delay": {"delay": 0.02, "jitter": 0.005}, "loss-random": {"loss": 0.01}}},
                         {"kind": "tbf", "handle": "10:", "options": {"rate": 2500000}}])
        rb = links.parse_readback(js)
        self.assertEqual(rb, {"delay_ms": 20.0, "jitter_ms": 5.0, "loss_pct": 1.0, "rate_mbit": 20.0})
        self.assertTrue(links.readback_matches({"delay_ms": 20, "jitter_ms": 5, "loss_pct": 1, "rate_mbit": 20}, rb))
        self.assertFalse(links.readback_matches({"delay_ms": 20, "jitter_ms": 5, "loss_pct": 1}, rb))  # tbf left over
        self.assertTrue(links.readback_matches({}, links.parse_readback('[{"kind":"netem","options":{"limit":10000}}]')))

    def test_script(self):
        s = links.as_script(links.link_cmds({"rate_mbit": 10}, None))
        self.assertTrue(s.startswith("set -e"))
        self.assertIn("tc qdisc del dev ifb0 parent 1:1 handle 10: 2>/dev/null || true", s)

    def test_rtt_and_ping_parse(self):
        self.assertEqual(links.expected_rtt_ms({"delay_ms": 10}, {"delay_ms": 25}), 35.0)
        txt = ("20 packets transmitted, 19 received, 5% packet loss, time 1900ms\n"
               "rtt min/avg/max/mdev = 100.1/100.2/100.4/0.03 ms")
        s = ping_stats(txt)
        self.assertEqual((s["sent"], s["received"], s["loss_pct"], s["rtt_avg_ms"]), (20, 19, 5.0, 100.2))


if __name__ == "__main__":
    unittest.main()
