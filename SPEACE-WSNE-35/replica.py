"""Replica offline con soli Python e NumPy. Non rilegge sensori."""
import json,tempfile,csv,math
from pathlib import Path
from statistics import mean
from analisi import ROOT,analyze,GROUPS,SEEDS


def verify():
    report = json.loads((ROOT/"risultati.json").read_bytes())
    cpm = json.loads((ROOT/"cpm35.json").read_bytes())
    hw = report["hardware"]
    assert cpm["digest"]==hw["cpm"]=="f4b531cb4856ea28e54816b6a334fe87389547f8e509fd019c0417a5ac856238"
    assert hw["protocol"]=="d1c92a6e256df0d15cab16a101cde7c9cb195677"
    assert hw["reference"]=="340eff67a9f33a470d306904c729af12fa3235ad8e6fe2353ea60a2c1500285e"
    scores = {}
    with (ROOT/"costi.csv").open() as f:
        rows = list(csv.DictReader(f))
    for g in GROUPS:
        reply = cpm["advice"][g]
        assert reply["status"]=="PROPOSAL" and reply["mode"]=="adaptive"
        a = reply["ranking"][0]
        m = report["ALL"][g]["mean"]
        assert a["quality"]==m["quality"] and a["estimated_j"]==m["joules"] and a["expected_s"]==m["seconds"]
        scores[g] = (1-m["brier"])/(1+m["seconds"]/30+m["joules"]/3000)
        assert math.isclose(a["score"],scores[g],abs_tol=1e-10)
    assert cpm["direct"]==max(scores,key=scores.get)
    def brier(g):
        return [float(r["brier"]) for r in rows if r["group"]==g]
    diff = [x-y for x,y in zip(brier(GROUPS[2]),brier(GROUPS[0]))]
    hits = sum(abs(sum(x if i>>j&1 else -x for j,x in enumerate(diff)))>=abs(sum(diff))-1e-13 for i in range(1024))
    assert hits/1024==report["comparisons"][GROUPS[2]+"/"+GROUPS[0]]["brier"]["p"]
    long = json.loads((ROOT/"controllo_nvml.json").read_bytes())
    assert set(long)==set(map(str,SEEDS))
    assert all(r["end"][0]>r["start"][0] and r["end"][1]>r["start"][1] for r in long.values())
    print("EARLY 256 ripetizioni, J per lotto di 1024",mean((r["end"][0]-r["start"][0])/256000 for r in long.values()))


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Avviare senza -O")
    with tempfile.TemporaryDirectory() as work:
        out = Path(work)
        analyze(out)
        for name in ("risultati.json","costi.csv","contesti.csv","addestramento.csv"):
            assert (out/name).read_bytes()==(ROOT/name).read_bytes(),name
    verify()
    print("Replica identica e verifica CPM01 superata.")
