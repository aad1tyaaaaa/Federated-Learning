import unittest

from emu import links
from emu.orchestrator import ping_stats


class TestLinks(unittest.TestCase):
    def test_netem_plus_tbf(self):
        cmds = links.link_cmds({"delay_ms": 50, "loss_pct": 1.0, "rate_mbit": 5}, {"delay_ms": 50})
        flat = [" ".join(c) for c in cmds]
        self.assertIn("tc qdisc add dev eth0 root handle 1: netem limit 10000 delay 50ms loss 1.0%", flat)
        self.assertIn("tc qdisc add dev eth0 parent 1:1 handle 10: tbf rate 5mbit burst 32kbit latency 400ms", flat)
        self.assertIn("tc qdisc add dev ifb0 root handle 1: netem limit 10000 delay 50ms", flat)
        self.assertFalse(any("ifb0" in f and "tbf" in f for f in flat))

    def test_rate_only_and_none(self):
        flat = [" ".join(c) for c in links.link_cmds({"rate_mbit": 10}, None)]
        self.assertIn("tc qdisc add dev eth0 root handle 10: tbf rate 10mbit burst 32kbit latency 400ms", flat)
        self.assertEqual(len(flat), 3)  # del eth0, add tbf, del ifb0 (downlink unshaped)
        self.assertEqual(links.expected_rtt_ms({"delay_ms": 10}, {"delay_ms": 25}), 35.0)

    def test_jitter(self):
        flat = " ".join(links.link_cmds({"delay_ms": 20, "jitter_ms": 5}, None)[1])
        self.assertIn("delay 20ms 5ms distribution normal", flat)

    def test_ping_parse(self):
        txt = ("20 packets transmitted, 19 received, 5% packet loss, time 1900ms\n"
               "rtt min/avg/max/mdev = 100.1/100.2/100.4/0.03 ms")
        s = ping_stats(txt)
        self.assertEqual((s["sent"], s["received"], s["loss_pct"], s["rtt_avg_ms"]), (20, 19, 5.0, 100.2))


if __name__ == "__main__":
    unittest.main()
