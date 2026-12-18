"""Riscontro a partire dai CSV, senza PyTorch né caricamento del simulatore."""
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
            result[int(row["seed"]),row["group"]].append(row)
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
    assert set(forks)=={key for key in costs if key[1] in ("CF","PERSIST")}
    assert set(feedback)=={key for key in costs if key[1] in ("HIST","META")}
    measured = {}
    for key,rows in costs.items():
        seed,g = key
        assert len(rows)==1
        item = rows[0]
        seq = cycles[key]
        assert [int(r["cycle"]) for r in seq]==list(range(1,38))
        assert int(item["pair"])==(seed-2801)%10+1
        assert item["stage"]==("target" if seed>2810 else "source")
        for field in ("joules","seconds","steps","alt_steps"):
            near(sum(float(x[field]) for x in seq),item[field])
        near(float(item["steps"])+float(item["alt_steps"]),item["total_steps"])
        near(float(item["joules"])-float(item["seconds"])*float(item["idle_w"]),item["net"])
        branches = forks.get(key,[])
        history = feedback.get(key,[])
        near(sum(int(x["alternative_steps"]) for x in branches),item["alt_steps"])
        near(sum(int(x["action"])!=int(x["cold_action"]) for x in branches),item["switched"])
        near(len(branches)+len(history),item["choices"])
        near(sum(bool(x["outcome"]) for x in branches+history),item["completed"])
        carried = costs[seed-10,g][0]["completed"] if g=="PERSIST" and seed>2810 else 0
        near(item["inherited"],carried)
        for x in branches:
            assert int(x["alternative_steps"])==(24 if x["action"]=="0" else int(x["auto_steps"]))
            if x["outcome"]:
                near(min(1,float(x["auto_mse"])*20)-min(1,float(x["full_mse"])*20),x["effect"])
        for x in branches+history:
            if x["outcome"]:
                assert 3<=int(x["outcome"])-int(x["decision"])<=6
        gaps = absences[key]
        near(len(gaps),item["episodes"])
        assert all(int(x["return_cycle"])-int(x["exit_cycle"])==4 for x in gaps)
        measured[key] = mean(float(x["pre_mse"]) for x in gaps)
        near(measured[key],item["suspended"])
    diff = [measured[s,"PERSIST"]-measured[s,"CF"] for s in range(2811,2821)]
    count = sum(abs(sum(v))>=abs(sum(diff))-1e-13 for v in product(*[(x,-x) for x in diff]))
    test = results["comparisons"]["PERSIST-CF"]["suspended"]
    near(test["delta"],mean(diff))
    near(test["p"],count/1024)
    print("Test indipendente",count,"/ 1024")
    for group,part in results["ALL"].items():
        for k,v in part["mean"].items():
            near(v,mean(float(row[0][k]) for (_,g),row in costs.items() if g==group))


if __name__=="__main__":
    validate()
