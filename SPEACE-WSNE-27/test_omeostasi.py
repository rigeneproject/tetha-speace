"""Controlli sui registri reali senza inizializzare PyTorch, NVML o CPM01."""
import gzip
import json
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parent
for n in (19,24,25):
    sys.path.insert(0,str(root.parent/f"SPEACE-WSNE-{n}"))
from verifica27 import GateAudit
from bilancio import check_run

profiles = json.loads((root.parent/"SPEACE-WSNE-20"/"risultati.json").read_bytes())["ALL"]
full = profiles["REG24"]["mean"]["joules"]
ratio = profiles["META"]["mean"]["joules"]/full
old = json.loads((root.parent/"SPEACE-WSNE-25"/"risultati.json").read_bytes())["ALL"]
base = (old["CF"]["mean"]["joules"]-old["META"]["mean"]["joules"])/old["CF"]["mean"]["choices"]


def load(group="HOME-VOI"):
    with gzip.open(root/"blocchi"/"01.json.gz","rt") as file:
        return next(r for r in json.load(file)["runs"] if r["group"]==group)


def replay(r):
    ledger = check_run(r,base,full/179)
    observer = GateAudit(r,base*179/full)
    for row in r["rows"]:
        cycle = r["cycles"][row["c"]-1]
        over = row["used_before"]-2240*(row["c"]-1)/37
        observer.factor = 1+max(0,min(1,over/224)) if r["group"]=="HOME-VOI" else 1.
        observer.relative_cost = observer.factor*row["cost_j"]*179/full
        observer.step(row,row["extend"] and not row["risk"],max(cycle["pred"]),
                      cycle["budget"]["effective"],ratio)
    observer.finish(r)
    return ledger


class Homeostasis(unittest.TestCase):
    def test_complete_block(self):
        for g in ("STEP","UNC","VOI","CAP","HOME-VOI"):
            with self.subTest(g=g):
                self.assertEqual(len(replay(load(g))),37)

    def test_reference_example(self):
        r = load()
        self.assertEqual((r["seed"],r["flow"]),(3005,"IID"))
        row = next(a for a in r["rows"] if a["k"]==3 and a["c"]==12)
        self.assertEqual((row["used_before"],row["wallet_before"],row["reassigned"]),(928,16,8))

    def test_fake_credit(self):
        r = load()
        r["rows"][0]["wallet_before"] = 8
        with self.assertRaises(AssertionError):
            replay(r)

    def test_missing_charge(self):
        r = load()
        next(a for a in r["rows"] if a["reassigned"])["reassigned"] = 0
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

    def test_pressure(self):
        r = load()
        next(a for a in r["rows"] if "gate" in a)["gate"]["pressure"] += .25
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
