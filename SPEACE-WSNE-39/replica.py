"""Replica offline con soli Python e NumPy. Non rilegge sensori."""
import json,tempfile,csv,math
import numpy as np
from pathlib import Path
from grafico import render
from analisi import ROOT,analyze,GROUPS,SEEDS,read


def verify():
    report = json.loads((ROOT/"risultati.json").read_bytes())
    cpm = json.loads((ROOT/"cpm39.json").read_bytes())
    hw = report["hardware"]
    assert cpm["digest"]==hw["cpm"]=="f4b531cb4856ea28e54816b6a334fe87389547f8e509fd019c0417a5ac856238"
    assert hw["protocol"]=="e9c04d1d72282eeba80bb58bc89085cbaa35984b"
    assert hw["reference"]=="340eff67a9f33a470d306904c729af12fa3235ad8e6fe2353ea60a2c1500285e"
    control = json.loads((ROOT/"controllo_nvml.json").read_bytes())
    assert set(control)==set(map(str,SEEDS))
    for seed in SEEDS:
        row = control[str(seed)]
        assert row["reps"]==64 and all(b>a for a,b in zip(row["start"],row["end"]))
        np.testing.assert_allclose(row["weights"],read(seed)["risk"]["weights"],atol=1e-10)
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
    def total(g):
        return [float(r["total"]) for r in rows if r["group"]==g]
    diff = [x-y for x,y in zip(total(GROUPS[4]),total(GROUPS[1]))]
    hits = sum(abs(sum(x if i>>j&1 else -x for j,x in enumerate(diff)))>=abs(sum(diff))-1e-13 for i in range(1024))
    assert hits/1024==report["comparisons"][GROUPS[4]+"/"+GROUPS[1]]["total"]["p"]


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Avviare senza -O")
    with tempfile.TemporaryDirectory() as work:
        out = Path(work)
        analyze(out)
        render(out)
        for name in ("risultati.json","costi.csv","episodi.csv","andamento.svg","addestramento.csv"):
            assert (out/name).read_bytes()==(ROOT/name).read_bytes(),name
    verify()
    print("Replica identica e verifica CPM01 superata.")
