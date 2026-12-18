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
    feedback = grouped("feedback")
    results = json.loads(Path("risultati.json").read_bytes())
    assert len(costs)==100 and set(costs)==set(cycles)==set(absences)
    assert set(forks)=={key for key in costs if key[-1] in ("CF","UNC","VOI")}
    assert set(feedback)=={key for key in costs if key[-1]=="HIST"}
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
        history = feedback.get(key,[])
        measured[key] = sum(int(x["alt_steps"]) for x in branches)
        near(measured[key],item["alt_steps"])
        near(sum(int(x["fork"]) for x in branches),item["forks"])
        near(len(branches)+len(history),item["choices"])
        near(sum(bool(x["effect"]) for x in branches)+sum(bool(x["outcome"]) for x in history),
             item["completed"])
        for x in branches:
            selected = g=="CF" or x[g]=="1"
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
    diff = [mean(measured[s,f,"VOI"]-measured[s,f,"CF"] for f in ("STR","IID"))
            for s in range(2901,2911)]
    count = sum(abs(sum(v))>=abs(sum(diff)) for v in product(*[(x,-x) for x in diff]))
    test = results["comparisons"]["VOI-CF"]["alt_steps"]
    near(test["delta"],mean(diff))
    near(test["p"],count/1024)
    print("Test indipendente",count,"/ 1024")
    for group,part in results["ALL"].items():
        for k,v in part["mean"].items():
            near(v,mean(float(row[0][k]) for (_,_,g),row in costs.items() if g==group))


if __name__=="__main__":
    validate()
