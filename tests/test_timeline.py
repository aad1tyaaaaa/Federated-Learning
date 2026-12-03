"""Timeline expansion (determinism), runner semantics/timing with a fake backend, presets,
and the run-length model."""
import os
import tempfile
import threading
import time
import unittest

from emu import links, presets, runlength, timeline

TOL_S = 0.15  # in-process tolerance for applying an event (docker runs state theirs: 1 s)


class FakeBackend:
    """Interprets the tc commands it is given, so readback reflects what was applied."""

    def __init__(self):
        self.calls, self.lock = [], threading.Lock()
        self.state = {}

    def tc(self, container, cmds):
        st = self.state.setdefault(container, {})
        for cmd, _ in cmds:
            if cmd[0] != "tc" or cmd[2] not in ("replace", "del") or "dev" not in cmd:
                continue
            dev = cmd[cmd.index("dev") + 1]
            d = st.setdefault(dev, {"delay_ms": 0.0, "jitter_ms": 0.0, "loss_pct": 0.0, "rate_mbit": None})
            if "netem" in cmd:
                a = cmd[cmd.index("netem") + 3:]
                d.update(delay_ms=0.0, jitter_ms=0.0, loss_pct=0.0)
                if "delay" in a:
                    i = a.index("delay")
                    d["delay_ms"] = float(a[i + 1].rstrip("ms"))
                    if i + 2 < len(a) and a[i + 2].endswith("ms"):
                        d["jitter_ms"] = float(a[i + 2].rstrip("ms"))
                if "loss" in a:
                    d["loss_pct"] = float(a[a.index("loss") + 1].rstrip("%"))
            elif "tbf" in cmd:
                d["rate_mbit"] = float(cmd[cmd.index("rate") + 1].rstrip("mbit"))
            elif cmd[2] == "del":
                d["rate_mbit"] = None
        with self.lock:
            self.calls.append((time.monotonic(), container, "tc", [c for c, _ in cmds]))
        return True, "", {dev: dict(v) for dev, v in st.items()}

    def docker(self, verb, container):
        with self.lock:
            self.calls.append((time.monotonic(), container, verb, None))
        return True, ""


BASE = {0: ({"delay_ms": 5, "rate_mbit": 100}, {"delay_ms": 5, "rate_mbit": 100}),
        1: ({"delay_ms": 10, "rate_mbit": 50}, {"delay_ms": 10, "rate_mbit": 50})}


class TestExpand(unittest.TestCase):
    def harsh(self, seed):
        base, tl = presets.network("harsh", 4)
        return timeline.expand(tl, dict(enumerate(base)), seed, 1800)

    def test_same_seed_identical_timeline(self):
        a, b, c = self.harsh(0), self.harsh(0), self.harsh(1)
        self.assertEqual(a, b)
        self.assertEqual(a["sha256"], b["sha256"])
        self.assertNotEqual(a["events"], c["events"])
        # outages are fixed in wall-clock time, independent of the seed
        out = lambda x: [(e["t"], e["cid"], e["kind"]) for e in x["events"] if e["kind"] != "link"]
        self.assertEqual(out(a), out(c))
        self.assertEqual(out(a), [(150, 1, "pause"), (180, 1, "unpause"), (270, 2, "blackhole_on"),
                                  (310, 2, "blackhole_off"), (420, 3, "pause"), (450, 3, "unpause")])

    def test_ge_chain(self):
        ge = {"step_s": 1, "p_gb": 0.15, "p_bg": 0.25, "good": {"loss_pct": 2.0},
              "bad": {"rate_factor": 0.2, "loss_pct": 10.0}}
        evs, states = timeline.gilbert_elliott(0, {"delay_ms": 5, "rate_mbit": 100}, {"rate_mbit": 50},
                                               ge, seed=3, duration_s=40000)
        self.assertAlmostEqual(sum(states) / len(states), 0.15 / 0.4, delta=0.02)  # stationary P(bad)
        self.assertEqual(evs[0]["t"], 0)
        bad = next(e for e in evs if e["ge_state"] == "bad")
        self.assertEqual(bad["up"], {"delay_ms": 5, "rate_mbit": 20.0, "loss_pct": 10.0})
        self.assertEqual(bad["down"]["rate_mbit"], 10.0)
        kinds = [e["ge_state"] for e in evs]
        self.assertTrue(all(x != y for x, y in zip(kinds, kinds[1:])))  # events only on changes
        # a client's chain does not depend on which other clients are modelled
        e2, _ = timeline.gilbert_elliott(0, {"delay_ms": 5, "rate_mbit": 100}, {"rate_mbit": 50},
                                         ge, seed=3, duration_s=40000)
        self.assertEqual(evs, e2)

    def test_explicit_events_and_overlap(self):
        tl = {"events": [{"t": 5, "cid": 0, "action": "crash", "down_s": 3},
                         {"t": 2, "cid": 1, "action": "link", "up": {"delay_ms": 99}}]}
        x = timeline.expand(tl, BASE, 0, 100)
        self.assertEqual([(e["t"], e["kind"]) for e in x["events"]], [(2, "link"), (5, "kill"), (8, "start")])
        self.assertEqual(x["events"][0]["down"], BASE[1][1])  # unspecified direction keeps the base
        with self.assertRaises(ValueError):
            timeline.expand({"events": [{"t": 5, "cid": 0, "action": "sleep", "duration_s": 10},
                                        {"t": 8, "cid": 0, "action": "blackhole", "duration_s": 1}]}, BASE, 0, 100)

    def test_trace_csv(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "t.csv")
            with open(p, "w") as f:
                f.write("t_s,cid,dir,delay_ms,jitter_ms,loss_pct,rate_mbit\n"
                        "10,0,up,20,,1,5\n10,0,down,20,,,10\n30,1,both,,,,2\n")
            x = timeline.expand({"trace": p}, BASE, 0, 100)
        self.assertEqual(len(x["events"]), 2)
        e = x["events"][0]
        self.assertEqual((e["up"], e["down"]), ({"delay_ms": 20.0, "loss_pct": 1.0, "rate_mbit": 5.0},
                                                {"delay_ms": 20.0, "rate_mbit": 10.0}))


class TestRunner(unittest.TestCase):
    def run_timeline(self, events, base=BASE):
        x = timeline.expand({"events": events}, base, 0, 100)
        be = FakeBackend()
        r = timeline.Runner(x, {0: "c0", 1: "c1"}, base, be, time.monotonic())
        r.start()
        r.join(10)
        return r, be

    def test_events_apply_on_time(self):
        evs = [{"t": 0.1 * (i + 1), "cid": i % 2, "action": "link", "up": {"delay_ms": i}} for i in range(6)]
        r, _ = self.run_timeline(evs)
        s = r.summary(TOL_S)
        self.assertEqual(s["applied"], 6)
        self.assertEqual(s["late"], [])
        self.assertEqual(s["readback_mismatch"], [])
        self.assertTrue(all(rec["t_applied_start"] >= rec["t_planned"] - 0.01 for rec in r.records))
        self.assertLessEqual(s["lag_s"]["max"], TOL_S)

    def test_blackhole_restores_latest_link(self):
        r, be = self.run_timeline([{"t": 0.05, "cid": 0, "action": "blackhole", "duration_s": 0.2},
                                   {"t": 0.1, "cid": 0, "action": "link", "up": {"delay_ms": 42}}])
        recs = {rec["kind"]: rec for rec in r.records}
        self.assertEqual(recs["blackhole_on"]["readback"]["eth0"]["loss_pct"], 100.0)
        self.assertEqual(recs["blackhole_on"]["readback"]["ifb0"]["loss_pct"], 100.0)
        self.assertEqual(recs["link"]["readback"]["eth0"]["loss_pct"], 100.0)  # still dark
        self.assertEqual(recs["blackhole_off"]["readback"]["eth0"]["delay_ms"], 42.0)
        self.assertTrue(all(rec["readback_ok"] for rec in r.records))

    def test_paused_and_killed_containers_defer_link_changes(self):
        r, be = self.run_timeline([{"t": 0.05, "cid": 0, "action": "sleep", "duration_s": 0.15},
                                   {"t": 0.1, "cid": 0, "action": "link", "up": {"delay_ms": 7}},
                                   {"t": 0.05, "cid": 1, "action": "crash", "down_s": 0.15},
                                   {"t": 0.1, "cid": 1, "action": "link", "up": {"delay_ms": 8}}])
        by = {(rec["cid"], rec["kind"]): rec for rec in r.records}
        self.assertEqual(by[(0, "link")]["deferred"], "paused")
        self.assertEqual(by[(0, "unpause")]["readback"]["eth0"]["delay_ms"], 7.0)
        self.assertEqual(by[(1, "link")]["deferred"], "killed")
        start = by[(1, "start")]
        self.assertEqual(start["readback"]["eth0"]["delay_ms"], 8.0)
        verbs = [(c, v) for _, c, v, _ in be.calls]
        for v in ("pause", "unpause"):
            self.assertIn(("c0", v), verbs)
        for v in ("kill", "start"):
            self.assertIn(("c1", v), verbs)
        # a restarted container gets its ifb redirect again before the link
        tc_after_start = [cmds for _, c, v, cmds in be.calls if c == "c1" and v == "tc"][-1]
        self.assertEqual(tc_after_start[0][:3], ["ip", "link", "add"])

    def test_stop_skips_remaining(self):
        x = timeline.expand({"events": [{"t": 50, "cid": 0, "action": "link"}]}, BASE, 0, 100)
        r = timeline.Runner(x, {0: "c0", 1: "c1"}, BASE, FakeBackend(), time.monotonic())
        r.start()
        r.stop()
        r.join(5)
        self.assertEqual(r.summary(TOL_S)["skipped"], 1)


class TestDockerBackend(unittest.TestCase):
    def test_tc_runs_in_sidecar_and_start_restarts_it(self):
        calls = []

        class R:
            returncode, stdout, stderr = 0, "", ""

        def sh(cmd, check=True, timeout=None):
            calls.append(cmd)
            return R()

        be = timeline.DockerBackend(sh, {"c0": "c0-net"})
        be.tc("c0", links.link_cmds({"delay_ms": 5}, {"delay_ms": 5}))
        be.tc("c1", links.link_cmds({"delay_ms": 5}, {"delay_ms": 5}))  # no sidecar: exec in the client
        self.assertEqual([c[2] for c in calls], ["c0-net", "c1"])
        calls.clear()
        be.docker("start", "c0")
        be.docker("pause", "c0")
        self.assertEqual(calls, [["docker", "start", "c0"], ["docker", "restart", "-t", "0", "c0-net"],
                                 ["docker", "pause", "c0"]])


class TestPresets(unittest.TestCase):
    def test_axes(self):
        self.assertEqual(presets.system("severe", 4), [1, 2, 4, 8])
        self.assertEqual(presets.system("mild", 4), [1, 1, 2, 4])
        self.assertEqual(presets.alpha("0.1"), 0.1)
        self.assertEqual(presets.alpha(100), 100.0)
        with self.assertRaises(ValueError):
            presets.alpha(0.3)
        st, tl = presets.network("stable", 4)
        self.assertEqual(tl, {})
        self.assertEqual(st[3], ({"delay_ms": 40, "rate_mbit": 10}, {"delay_ms": 40, "rate_mbit": 10}))
        mo, _ = presets.network("moderate", 4)
        self.assertEqual(mo[0][0], {"delay_ms": 5, "rate_mbit": 100, "jitter_ms": 1.25, "loss_pct": 1.0})
        _, h = presets.network("harsh", 4)
        self.assertEqual(len(h["events"]), 3)
        ge = h["gilbert_elliott"][0]
        mean_loss = (ge["p_bg"] * ge["good"]["loss_pct"] + ge["p_gb"] * ge["bad"]["loss_pct"]) / (ge["p_gb"] + ge["p_bg"])
        self.assertAlmostEqual(mean_loss, 2.5)
        self.assertEqual(ge["bad"], {"rate_factor": 0.2, "loss_pct": 5.0})


class TestRunLength(unittest.TestCase):
    def test_model(self):
        # 6.65 MB over 10 Mbit: ~5.6 s at 95 % goodput plus slow start round trips
        t = runlength.transfer_s(6_653_480, 10, 80)
        self.assertGreater(t, 5.6)
        self.assertLess(t, 6.5)
        # loss caps TCP goodput (Mathis): 1 % at 80 ms RTT ~ 1.8 Mbit/s
        self.assertAlmostEqual(runlength.goodput_mbit(100, 80, 1.0), 1.77, places=1)
        p = runlength.predict_round([100, 100, 200, 400], 50, 6_653_480, [b for b in presets.network("stable", 4)[0]])
        self.assertAlmostEqual(p["clients"][3]["compute_s"], 20.0)
        self.assertEqual(p["round_s"], round(max(c["total_s"] for c in p["clients"]) + runlength.AGG_S, 3))


if __name__ == "__main__":
    unittest.main()
