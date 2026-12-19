"""Controlli sui registri reali senza inizializzare PyTorch, NVML o CPM01."""
import gzip
import json
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parent
for n in (19,24,25):
    sys.path.insert(0,str(root.parent/f"SPEACE-WSNE-{n}"))
from verifica29 import GateAudit
from bilancio import check_run

profiles = json.loads((root.parent/"SPEACE-WSNE-20"/"risultati.json").read_bytes())["ALL"]
full = profiles["REG24"]["mean"]["joules"]
ratio = profiles["META"]["mean"]["joules"]/full
old = json.loads((root.parent/"SPEACE-WSNE-25"/"risultati.json").read_bytes())["ALL"]
base = (old["CF"]["mean"]["joules"]-old["META"]["mean"]["joules"])/old["CF"]["mean"]["choices"]


def load(group="META"):
    with gzip.open(root/"blocchi"/"01.json.gz","rt") as file:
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
        for g in ("CAP","RESERVE","STEPS","ENERGY","META"):
            with self.subTest(g=g):
                self.assertEqual(len(replay(load(g))),37)

    def test_reference_example(self):
        r = load()
        self.assertEqual((r["seed"],r["flow"]),(3206,"IID"))
        self.assertEqual(r["cycles"][0]["plan"]["future"],2016)
        self.assertEqual(r["cycles"][3]["plan"]["future"],1584)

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
        r = load("CAP")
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

    def test_energy_alone_blocks(self):
        r = load("RESERVE")
        a = next(a for a in r["rows"] if a.get("gate",{}).get("VOI")
                 and a["available"]>=48 and a["energy_left"]<a["cost_j"])
        self.assertFalse(a["gate"]["open"])
        a["gate"]["open"] = True
        with self.assertRaises(AssertionError):
            replay(r)

    def test_spurious_reserve(self):
        r = load("CAP")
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
        for g,key in [("STEPS","forecast_j"),("ENERGY","rate"),("META","rate")]:
            with self.subTest(group=g):
                r = load(g)
                r["cycles"][2]["plan"][key] -= 1
                with self.assertRaises(AssertionError):
                    replay(r)

    def test_bad_timing(self):
        r = load()
        x = next(a for a in r["rows"] if "timing" in a)["timing"]
        x[1] = x[0]-1
        with self.assertRaises(AssertionError):
            replay(r)


if __name__=="__main__":
    unittest.main()
