"""Controlli sui registri reali senza inizializzare PyTorch, NVML o CPM01."""
import gzip
import json
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parent
for n in (19,24,25):
    sys.path.insert(0,str(root.parent/f"SPEACE-WSNE-{n}"))
from verifica33 import GateAudit
from bilancio import check_run

profiles = json.loads((root.parent/"SPEACE-WSNE-20"/"risultati.json").read_bytes())["ALL"]
full = profiles["REG24"]["mean"]["joules"]
ratio = profiles["META"]["mean"]["joules"]/full
old = json.loads((root.parent/"SPEACE-WSNE-25"/"risultati.json").read_bytes())["ALL"]
base = (old["CF"]["mean"]["joules"]-old["META"]["mean"]["joules"])/old["CF"]["mean"]["choices"]


def load(group="RETURN-META",block=1):
    with gzip.open(root/"blocchi"/f"{block:02}.json.gz","rt") as file:
        return next(r for r in json.load(file)["runs"] if r["group"]==group)


def replay(r):
    ledger = check_run(r,base,full/179)
    observer = GateAudit(r,base*179/full)
    for row in r["rows"]:
        cycle = r["cycles"][row["c"]-1]
        observer.relative_cost = row["cost_j"]*179/full
        observer.step(row,row["extend"] and not row["risk"],max(cycle["pred"]),
                      cycle["budget"]["effective"],ratio)
    observer.finish(r)
    return ledger


class Homeostasis(unittest.TestCase):
    def test_complete_block(self):
        for g in ("RANDOM","RESET-META","LOCAL-META","TIMER-META","RETURN-META"):
            with self.subTest(g=g):
                self.assertEqual(len(replay(load(g))),37)

    def test_reference_example(self):
        r = load()
        self.assertEqual((r["seed"],r["flow"]),(3603,"IID"))
        self.assertEqual(r["cycles"][0]["plan"]["future"],1728)
        self.assertEqual(r["cycles"][3]["plan"]["future"],1848)

    def test_fake_forecast(self):
        for name in ("future","future_j","demand","forecast_j","observed_j","sample"):
            with self.subTest(field=name):
                r = load()
                r["cycles"][3]["plan"][name] += 1
                with self.assertRaises(AssertionError):
                    replay(r)

    def test_missing_charge(self):
        r = load()
        r["rows"][3]["used_before"] -= 8
        with self.assertRaises(AssertionError):
            replay(r)

    def test_energy_gate(self):
        r = load()
        next(a for a in r["rows"] if a.get("gate",{}).get("open"))["gate"]["open"] = False
        with self.assertRaises(AssertionError):
            replay(r)

    def test_cap_violated(self):
        r = load("RESET-META")
        next(a for a in r["rows"] if a["maximum"]<24)["maximum"] = 24
        with self.assertRaises(AssertionError):
            replay(r)

    def test_corrupted_cost(self):
        r = load()
        r["cycles"][4]["cost_after"] *= .5
        with self.assertRaises(AssertionError):
            replay(r)

    def test_bad_balance(self):
        r = load()
        next(a for a in r["rows"] if "gate" in a)["energy_left"] += .25
        with self.assertRaises(AssertionError):
            replay(r)

    def test_power_sign(self):
        r = load()
        r["cycles"][3]["mw"] = -1
        with self.assertRaises(AssertionError):
            replay(r)

    def test_no_learning_control(self):
        baseline = load("RANDOM")
        choices = [c["plan"]["assignment"] for c in baseline["cycles"][:36:3]]
        self.assertTrue(all(x["p"]==.5 and x["value"]==0 for x in choices))
        for name in ("RETURN-META","TIMER-META","LOCAL-META","RESET-META"):
            other = load(name)
            self.assertEqual([x["draw"] for x in choices],
                             [c["plan"]["assignment"]["draw"] for c in other["cycles"][:36:3]])

    def test_spurious_reserve(self):
        r = load("RESET-META")
        r["cycles"][0]["plan"]["future"] = 8
        with self.assertRaises(AssertionError):
            replay(r)

    def test_assignment(self):
        for name in ("action","p","draw","value","utility","target"):
            with self.subTest(field=name):
                r = load()
                r["cycles"][5]["plan"]["assignment"][name] += .1
                with self.assertRaises(AssertionError):
                    replay(r)

    def test_premature_learning(self):
        r = load()
        r["cycles"][0]["plan"]["assignment"]["target"] = 0.
        with self.assertRaises(AssertionError):
            replay(r)

    def test_separate_rates(self):
        for g,key in [("LOCAL-META","forecast_j"),("RESET-META","rate"),("RETURN-META","rate")]:
            with self.subTest(group=g):
                r = load(g)
                r["cycles"][2]["plan"][key] -= 1
                with self.assertRaises(AssertionError):
                    replay(r)

    def test_registered_recall(self):
        for name,wake in [("RESET-META",0),("TIMER-META",31),("RETURN-META",34)]:
            r = load(name,2)
            replay(r)
            self.assertEqual(r["source"],dict(motif=[0,1,2],found=13,sleep=22,wake=wake,count=7))
            self.assertEqual(r["cycles"][21]["plan"]["assignment"]["value"],0.)

    def test_changed_probability_same_choice(self):
        a = load(block=2)["cycles"][33]["plan"]["assignment"]
        self.assertLess(a["prior"],0)
        self.assertEqual(a["p"],.75)
        self.assertLess(a["draw"],.25)
        self.assertEqual(a["action"],1)

    def test_tampered_snapshot(self):
        for field in ("found","sleep","wake","count","motif"):
            r = load(block=2)
            r["cycles"][33]["plan"]["assignment"]["state"][field] = -1
            with self.assertRaises(AssertionError):
                replay(r)

    def test_premature_recall(self):
        r = load(block=2)
        r["cycles"][30]["plan"]["assignment"]["dormant"] = False
        with self.assertRaises(AssertionError):
            replay(r)

    def test_wrong_prediction(self):
        r = load(block=2)
        r["cycles"][33]["plan"]["assignment"]["prior"] += .1
        with self.assertRaises(AssertionError):
            replay(r)

    def test_corrupted_observation(self):
        r = load(block=2)
        r["cycles"][32]["obs"] = None
        with self.assertRaises(AssertionError):
            replay(r)

    def test_local_isolated(self):
        r = load("LOCAL-META",2)
        r["source"] = load(block=2)["source"]
        with self.assertRaises(AssertionError):
            replay(r)

    def test_rotated_recurrence(self):
        from importlib.util import module_from_spec,spec_from_file_location
        from types import SimpleNamespace
        from unittest.mock import patch
        import numpy as np
        spec = spec_from_file_location("policy33",root/"piano.py")
        module = module_from_spec(spec)
        with patch.dict(sys.modules,{"selezione":SimpleNamespace(Selective=object)}):
            spec.loader.exec_module(module)
        p = object.__new__(module.Regulation)
        p.name = "RETURN-META"
        p.source = dict(found=0,sleep=0,wake=0,motif=None,count=0)
        p.temporal_local,p.temporal_vector = 2*np.eye(3),np.ones(3)
        p.saved = None
        p.signals = [1,2,0,1,2]
        p.recall(13)
        p.signals.extend([0,0,0])
        p.recall(16)
        p.temporal_vector[:] = -1
        for seq in ([0,2,1,0,2],[0,1,None,0,1]):
            p.signals = list(seq)
            p.recall(22)
            self.assertEqual(p.source["wake"],0)
        p.signals = [2,0,1,2,0]
        p.recall(28)
        self.assertEqual(p.source["wake"],28)
        np.testing.assert_array_equal(p.temporal_vector,np.ones(3))
        np.testing.assert_array_equal(p.temporal_local,2*np.eye(3))

    def test_bad_timing(self):
        r = load()
        x = next(a for a in r["rows"] if "timing" in a)["timing"]
        x[1] = x[0]-1
        with self.assertRaises(AssertionError):
            replay(r)


if __name__=="__main__":
    unittest.main()
