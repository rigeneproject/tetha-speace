"""Riscontro dei risultati partendo dai CSV e controllo delle sessioni fisiche."""
import csv
from collections import Counter
import itertools
import json
from pathlib import Path
from statistics import mean


def read(name):
    with open(name+".csv", newline="") as src:
        return list(csv.DictReader(src))


costs, cycles, feedback, episodes = map(read, ["costi","cicli","feedback","assenze"])
stats = json.loads(Path("risultati.json").read_bytes())
starts = json.loads(Path("hardware.json").read_bytes()).get("session_start_blocks",[1])
groups = list(stats["ALL"])
key = lambda r:(r["seed"],r["flow"],r["group"])
assert len(costs)==len(set(map(key,costs)))==100
assert len(cycles)==3700
for row in costs:
    visits = [r for r in cycles if key(r)==key(row)]
    gaps = [r for r in episodes if key(r)==key(row)]
    assert [int(r["cycle"]) for r in visits]==list(range(1,38))
    for field in ("steps","seconds","joules"):
        assert abs(sum(float(r[field]) for r in visits)-float(row[field]))<1e-7
    assert abs(mean(float(r["pre_mse"]) for r in gaps)-float(row["pre_mse"]))<1e-10
for g in groups:
    selected = [r for r in feedback if r["group"]==g]
    delays = Counter(int(r["outcome"])-int(r["decision"]) for r in selected if r["outcome"])
    assert all(3<=d<=6 for d in delays)
    m = stats["ALL"][g]["mean"]
    assert len(selected)==round(20*m["choices"])
    assert sum(delays.values())==round(20*m["completed"])
    print(g,len(selected),sum(int(r["action"]) for r in selected),dict(sorted(delays.items())))
for start,end in zip(starts,starts[1:]+[21]):
    section = costs[5*(start-1):5*(end-1)]
    print("Blocchi",start,end-1)
    for g in groups:
        rows = [r for r in section if r["group"]==g]
        print(g,*(round(mean(float(r[f]) for r in rows),6)
                  for f in ("pre_mse","steps","seconds","joules","net")))


def paired(g,seed):
    rows = [r for r in costs if r["group"]==g and int(r["seed"])==seed]
    assert len(rows)==2
    return mean(float(r["pre_mse"]) for r in rows)


d = [paired("META",s)-paired("STEP",s) for s in range(2701,2711)]
count = sum(abs(sum(v))>=abs(sum(d))-1e-13 for v in itertools.product(*[(x,-x) for x in d]))
assert count/1024==stats["comparisons"]["META-STEP"]["suspended"]["p"]
print("Test esatto",count,"/ 1024")
