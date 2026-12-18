"""Riscontro dei costi e del test dai soli CSV e dal riepilogo."""
from collections import defaultdict
import csv
from itertools import product
import json
from math import isclose
from pathlib import Path
from statistics import mean


def grouped(name):
    result = defaultdict(list)
    with open(name+".csv",newline="") as src:
        for row in csv.DictReader(src):
            result[int(row["seed"]),row["flow"],row["group"]].append(row)
    return result


def near(x,y):
    assert isclose(float(x),float(y),rel_tol=1e-10,abs_tol=1e-10),(x,y)


def validate():
    costs = grouped("costi")
    cycles = grouped("cicli")
    forks = grouped("rami")
    absences = grouped("assenze")
    budgets = grouped("bilancio")
    results = json.loads(Path("risultati.json").read_bytes())
    assert len(costs)==100 and set(costs)==set(cycles)==set(absences)
    assert set(forks)=={key for key in costs if key[-1] in ("CAP","HOME-VOI","UNC","VOI")}
    assert set(budgets)==set(costs)
    measured = {}
    for key,rows in costs.items():
        seed,flow,g = key
        assert len(rows)==1
        item = rows[0]
        seq = cycles[key]
        assert [int(r["cycle"]) for r in seq]==list(range(1,38))
        for field in ("joules","seconds","steps","alt_steps"):
            near(sum(float(x[field]) for x in seq),item[field])
        near(float(item["steps"])+float(item["alt_steps"]),item["total_steps"])
        near(float(item["joules"])-float(item["seconds"])*float(item["idle_w"]),item["net"])
        branches = forks.get(key,[])
        ledger = budgets[key]
        active = 0
        assert len(ledger)==37
        for b,r in zip(ledger,seq):
            active += int(r["steps"])+int(r["alt_steps"])
            assert int(b["used"])==active and b["cycle"]==r["cycle"]
            if g in ("HOME-VOI","CAP"):
                assert active<=2240
        near(sum(int(b["redirected"]) for b in ledger),item["redirected"])
        near(sum(int(b["limited"]) for b in ledger),item["limited"])
        near(mean(float(x["mse"]) for x in seq[-5:]),item["tail"])
        measured[key] = active
        near(sum(int(x["alt_steps"]) for x in branches),item["alt_steps"])
        near(sum(int(x["fork"]) for x in branches),item["forks"])
        near(len(branches),item["choices"])
        near(sum(bool(x["effect"]) for x in branches),item["completed"])
        for x in branches:
            selected = x["UNC" if g=="UNC" else "VOI"]=="1"
            if g in ("HOME-VOI","CAP") and int(x["used_before"])>2192:
                selected = False
            assert selected==bool(int(x["fork"]))
            assert int(x["UNC"])==int(float(x["uncertainty"])>=.03)
            assert int(x["VOI"])==int(float(x["value"])>float(x["cost"]))
            assert int(x["action"])==int(float(x["score"])>float(x["price"]))
            if x["end"]:
                assert 3<=int(x["end"])-int(x["decision"])<=6
            assert bool(x["effect"])==(selected and bool(x["end"]))
            if selected:
                assert int(x["alt_steps"])==(24 if x["action"]=="0" else int(x["auto_steps"]))
            else:
                assert x["alt_steps"]=="0" and not any(x[k] for k in ("auto_steps","auto_mse","full_mse","flip"))
            if x["effect"]:
                near(min(1,float(x["auto_mse"])*20)-min(1,float(x["full_mse"])*20),x["effect"])
        gaps = absences[key]
        near(len(gaps),item["episodes"])
        assert all(int(x["return_cycle"])-int(x["exit_cycle"])==4 for x in gaps)
        near(mean(float(x["pre_mse"]) for x in gaps),item["suspended"])
    for name in ("VOI","CAP","HOME-VOI"):
        seq = [r for key,rows in cycles.items() if key[-1]==name for r in rows]
        early = mean(float(r["mse"]) for r in seq if 5<=int(r["cycle"])<=32)
        late = [mean(float(r["mse"]) for r in seq if int(r["cycle"])==c) for c in range(33,38)]
        print(name,"MSE 5-32",round(early,6),"33-37",[round(x,6) for x in late])
        for empty in (True,False):
            sub = [float(rows[0]["tail"]) for key,rows in costs.items()
                   if key[-1]==name and (int(rows[0]["exhausted"])>0)==empty]
            if sub:
                print(name,"esaurimento",empty,len(sub),round(mean(sub),6))
    diff = [mean(measured[s,f,"HOME-VOI"]-measured[s,f,"VOI"] for f in ("STR","IID"))
            for s in range(3001,3011)]
    count = sum(abs(sum(v))>=abs(sum(diff)) for v in product(*[(x,-x) for x in diff]))
    test = results["comparisons"]["HOME-VOI-VOI"]["total_steps"]
    near(test["delta"],mean(diff))
    near(test["p"],count/1024)
    print("Test indipendente",count,"/ 1024")
    for group,part in results["ALL"].items():
        for k,v in part["mean"].items():
            near(v,mean(float(row[0][k]) for (_,_,g),row in costs.items() if g==group))


if __name__=="__main__":
    validate()
