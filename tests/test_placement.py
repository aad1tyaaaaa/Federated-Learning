"""Placement (emu/host_profile.py): the server and the tc sidecars (which use the server's
cpuset) never share a physical core with a client when the host has enough cores; when they
must, the affected clients are listed and warned about (planner, Phase 4)."""
import unittest

from emu.host_profile import placement


def topo(n_cores, smt=2):
    cores = [{"package": 0, "core_id": i, "cpus": [i + j * n_cores for j in range(smt)], "type": "uniform"}
             for i in range(n_cores)]
    return {"online": sorted(c for x in cores for c in x["cpus"]), "hybrid": False, "physical_cores": cores}


class TestPlacement(unittest.TestCase):
    def test_enough_cores_no_sharing(self):
        for n_cores, smt in ((5, 2), (8, 2), (6, 1)):
            t = topo(n_cores, smt)
            p = placement(t, 4)
            self.assertEqual(p["clients_sharing_server_core"], [])
            self.assertEqual(p["warnings"], [])
            server = {int(c) for c in p["server_cpuset"].split(",")}
            for cs in p["clients_cpuset"]:
                core = next(c for c in t["physical_cores"] if int(cs) in c["cpus"])
                self.assertFalse(server & set(core["cpus"]))

    def test_four_cores_smt_shares_and_warns(self):
        p = placement(topo(4, 2), 4)                 # the dev laptop: 4C/8T
        self.assertEqual(p["clients_cpuset"], ["0", "1", "2", "3"])
        self.assertEqual(p["server_cpuset"], "4,5,6,7")
        self.assertEqual(p["clients_sharing_server_core"], [0, 1, 2, 3])
        self.assertTrue(any("share a physical core" in w for w in p["warnings"]))


if __name__ == "__main__":
    unittest.main()
