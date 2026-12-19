"""Controlli sui registri reali senza inizializzare PyTorch, NVML o CPM01."""
import gzip
import json
from pathlib import Path
import sys
import unittest

root = Path(__file__).resolve().parent
for n in (19,24,25):
    sys.path.insert(0,str(root.parent/f"SPEACE-WSNE-{n}"))
from verifica31 import GateAudit
from bilancio import check_run

profiles = json.loads((root.parent/"SPEACE-WSNE-20"/"risultati.json").read_bytes())["ALL"]
full = profiles["REG24"]["mean"]["joules"]
ratio = profiles["META"]["mean"]["joules"]/full
old = json.loads((root.parent/"SPEACE-WSNE-25"/"risultati.json").read_bytes())["ALL"]
base = (old["CF"]["mean"]["joules"]-old["META"]["mean"]["joules"])/old["CF"]["mean"]["choices"]


def load(group="AUTONOMOUS-META",block=1):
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
        for g in ("RANDOM","TRANSFER-META","WEIGHTED-TRANSFER","GATED-TRANSFER","AUTONOMOUS-META"):
            with self.subTest(g=g):
                self.assertEqual(len(replay(load(g))),37)

    def test_reference_example(self):
        r = load()
        self.assertEqual((r["seed"],r["flow"]),(3406,"STR"))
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
        r = load("TRANSFER-META")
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

    def test_no_memory_leak(self):
        r = load("RANDOM")
        r["source"] = load("WEIGHTED-TRANSFER")["source"]
        with self.assertRaises(AssertionError):
            replay(r)

    def test_source(self):
        for name in ("WEIGHTED-TRANSFER","TRANSFER-META"):
            for field in ("seed","flow","response","design"):
                with self.subTest(name=name,field=field):
                    r = load(name)
                    src = r["source"]
                    if field=="seed":
                        src["seed"] += 1
                    elif field=="flow":
                        src["flow"] = "STR" if src["flow"]=="IID" else "IID"
                    elif field=="design":
                        src["design"][0][0] += 1
                    else:
                        src["response"][0] += 1
                    with self.assertRaises(AssertionError):
                        replay(r)

    def test_no_learning_control(self):
        baseline = load("RANDOM")
        choices = [c["plan"]["assignment"] for c in baseline["cycles"][:36:3]]
        self.assertTrue(all(x["p"]==.5 and x["value"]==0 for x in choices))
        for name in ("AUTONOMOUS-META","GATED-TRANSFER","WEIGHTED-TRANSFER","TRANSFER-META"):
            other = load(name)
            self.assertEqual([x["draw"] for x in choices],
                             [c["plan"]["assignment"]["draw"] for c in other["cycles"][:36:3]])

    def test_spurious_reserve(self):
        r = load("TRANSFER-META")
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
        for g,key in [("WEIGHTED-TRANSFER","forecast_j"),("TRANSFER-META","rate"),("AUTONOMOUS-META","rate")]:
            with self.subTest(group=g):
                r = load(g)
                r["cycles"][2]["plan"][key] -= 1
                with self.assertRaises(AssertionError):
                    replay(r)

    def test_decision_fields(self):
        for field in ("similarity","weight","score","local","full","dropped"):
            with self.subTest(field=field):
                r = load()
                r["cycles"][9]["plan"]["assignment"][field] += .2
                with self.assertRaises(AssertionError):
                    replay(r)

    def test_archived_signature(self):
        r = load()
        r["source"]["obs"][10] = 77
        with self.assertRaises(AssertionError):
            replay(r)

    def test_initial_gate(self):
        r = load("GATED-TRANSFER")
        self.assertEqual(r["cycles"][0]["plan"]["assignment"]["weight"],0.)
        r["cycles"][0]["plan"]["assignment"]["weight"] = 1.
        with self.assertRaises(AssertionError):
            replay(r)

    def test_temporary_zero_recovers(self):
        for block in (5,7):
            r = load(block=block)
            replay(r)
            choices = [c["plan"]["assignment"] for c in r["cycles"][:36:3]]
            self.assertEqual(choices[1]["weight"],0.)
            self.assertFalse(choices[1]["dropped"])
            self.assertGreater(choices[2]["weight"],0.)

    def test_persistent_exclusion(self):
        r = load(block=2)
        replay(r)
        choices = [c["plan"]["assignment"] for c in r["cycles"][:36:3]]
        self.assertFalse(choices[1]["dropped"])
        self.assertTrue(all(a["dropped"] and a["weight"]==0 for a in choices[2:]))
        choices[-1]["dropped"] = False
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
