"""Replica offline con soli Python e NumPy. Non rilegge sensori."""
import json,tempfile,csv,math
from pathlib import Path
from analisi import ROOT,analyze,GROUPS,SEEDS


def verify():
    report = json.loads((ROOT/"risultati.json").read_bytes())
    cpm = json.loads((ROOT/"cpm36.json").read_bytes())
    hw = report["hardware"]
    assert cpm["digest"]==hw["cpm"]=="f4b531cb4856ea28e54816b6a334fe87389547f8e509fd019c0417a5ac856238"
    assert hw["protocol"]=="9c8237dc4fb490f9b19592ddc537d71d2afa3f54"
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
    def joules(g):
        return [float(r["joules"]) for r in rows if r["group"]==g]
    diff = [x-y for x,y in zip(joules(GROUPS[4]),joules(GROUPS[1]))]
    hits = sum(abs(sum(x if i>>j&1 else -x for j,x in enumerate(diff)))>=abs(sum(diff))-1e-13 for i in range(1024))
    assert hits/1024==report["comparisons"][GROUPS[4]+"/"+GROUPS[1]]["joules"]["p"]


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Avviare senza -O")
    with tempfile.TemporaryDirectory() as work:
        out = Path(work)
        analyze(out)
        for name in ("risultati.json","costi.csv","contesti.csv","decisioni.csv","addestramento.csv"):
            assert (out/name).read_bytes()==(ROOT/name).read_bytes(),name
    verify()
    print("Replica identica e verifica CPM01 superata.")
