"""Test senza CUDA sui confini delle regole e su copie dei registri."""
import gzip
import json
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parent
for n in (19,24,25):
    sys.path.insert(0,str(root.parent/f"SPEACE-WSNE-{n}"))
from verifica26 import GateAudit,tests

profiles = json.loads((root.parent/"SPEACE-WSNE-20"/"risultati.json").read_bytes())["ALL"]
ratio = profiles["META"]["mean"]["joules"]/profiles["REG24"]["mean"]["joules"]
ref = json.loads((root.parent/"SPEACE-WSNE-25"/"risultati.json").read_bytes())["ALL"]
unit = (ref["CF"]["mean"]["joules"]-ref["META"]["mean"]["joules"])/ref["CF"]["mean"]["choices"]
relative = unit*179/profiles["REG24"]["mean"]["joules"]


def load(group):
    with gzip.open(root/"blocchi"/"01.json.gz","rt") as file:
        return next(r for r in json.load(file)["runs"] if r["group"]==group)


def replay(r):
    observer = GateAudit(r,relative)
    for row in r["rows"]:
        cycle = r["cycles"][row["c"]-1]
        observer.step(row,row["extend"] and not row["risk"],max(cycle["pred"]),
                      cycle["budget"]["effective"],ratio)
    observer.finish(r)
    return observer.effects


class SelectionTest(unittest.TestCase):
    def test_equal_uncertainty_different_value(self):
        x = [1.,0.,0.,0.,0.,1.]
        near = tests([],x,0.,relative)
        far = tests([],x,.2,relative)
        self.assertTrue(near["UNC"] and far["UNC"] and near["VOI"])
        self.assertFalse(far["VOI"])
        self.assertAlmostEqual(near["value"],.03*2/(6*3.141592653589793)**.5)

    def test_repeated_information_and_price(self):
        x = [1.,0.,0.,0.,0.,1.]
        self.assertFalse(tests([(x,.01)]*4,x,0.,relative)["UNC"])
        self.assertFalse(tests([],x,0.,100.)["VOI"])
        self.assertTrue(tests([],x,0.,0.)["VOI"])

    def test_real_log(self):
        for g in ("CF","UNC","VOI"):
            records = replay(load(g))
            self.assertTrue(records)
            self.assertEqual(len(records)==sum(r["fork"] for r in records),g=="CF")

    def test_wrong_value(self):
        r = load("VOI")
        next(a for a in r["rows"] if "gate" in a)["gate"]["value"] += .001
        with self.assertRaises(AssertionError):
            replay(r)

    def test_feedback_without_fork(self):
        r = load("UNC")
        row = next(a for a in r["rows"] if "expired" in a)
        row["effect"] = [row["expired"],0,[0.,0.],0.,0.]
        with self.assertRaises(AssertionError):
            replay(r)

    def test_omitted_cost(self):
        r = load("CF")
        row = next(a for a in r["rows"] if "alternative" in a and a["alternative"]["steps"]>0)
        row["alternative"]["steps"] = 0
        with self.assertRaises(AssertionError):
            replay(r)


if __name__=="__main__":
    unittest.main()
