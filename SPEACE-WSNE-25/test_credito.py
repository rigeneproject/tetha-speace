"""Controlli negativi sui registri reali, senza avviare CUDA."""
import gzip
import json
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parent
for n in (19,24):
    sys.path.insert(0,str(root.parent/f"SPEACE-WSNE-{n}"))
from verifica25 import TransferAudit

profiles = json.loads((root.parent/"SPEACE-WSNE-20"/"risultati.json").read_bytes())["ALL"]
ratio = profiles["META"]["mean"]["joules"]/profiles["REG24"]["mean"]["joules"]


def load(n,group):
    with gzip.open(root/"blocchi"/f"{n:02}.json.gz","rt") as file:
        return next(r for r in json.load(file)["runs"] if r["group"]==group)


def replay(r,prior):
    observer = TransferAudit(r,prior)
    for row in r["rows"]:
        cycle = r["cycles"][row["c"]-1]
        observer.step(row,row["extend"] and not row["risk"],max(cycle["pred"]),
                      cycle["budget"]["effective"],ratio)
    observer.finish(r)
    return observer.history


class CreditTest(unittest.TestCase):
    def test_target_requires_correct_source(self):
        src = replay(load(1,"PERSIST"),[])
        self.assertTrue(src)
        target = load(2,"PERSIST")
        replay(target,src)
        with self.assertRaises(AssertionError):
            replay(target,[])

    def test_no_memory_for_cf(self):
        with self.assertRaises(AssertionError):
            replay(load(2,"CF"),replay(load(1,"CF"),[]))

    def test_tampered_benefit(self):
        r = load(1,"CF")
        row = next(a for a in r["rows"] if "effect" in a)
        row["effect"][3] += .1
        with self.assertRaises(AssertionError):
            replay(r,[])

    def test_wrong_arm(self):
        r = load(1,"CF")
        row = next(a for a in r["rows"] if "alternative" in a)
        row["alternative"]["eligible"] = row["eligible"]
        with self.assertRaises(AssertionError):
            replay(r,[])

    def test_early_outcome(self):
        r = load(1,"CF")
        row = next(a for a in r["rows"] if "decision" in a)
        row["effect"] = [row["c"],0,[0.,0.],0.,0.]
        with self.assertRaises(AssertionError):
            replay(r,[])


if __name__=="__main__":
    unittest.main()
