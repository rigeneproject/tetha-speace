"""Riscontro dei costi e del test dai soli CSV e dal riepilogo."""
from collections import defaultdict
import csv
from itertools import product
import json
from math import isclose
from pathlib import Path
from statistics import mean,median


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
    assert set(forks)==set(costs)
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
            assert active<=2240
        near(mean(float(x["mse"]) for x in seq[4:32]),item["early"])
        near(mean(float(x["mse"]) for x in seq[4:]),item["global_mse"])
        for label,target,estimate,ref in [("steps","sample","demand",60),("j","observed_j","forecast_j",4)]:
            near(mean(abs(float(b[target])-float(b[estimate])) for b in ledger[1:]),item["mae_"+label])
            near(mean(abs(float(b[target])-ref) for b in ledger[1:]),item["fixed_"+label])
        near(sum(int(b["limited"]) for b in ledger),item["limited"])
        near(mean(float(x["mse"]) for x in seq[-5:]),item["tail"])
        near(mean(float(x["mse"]) for x in seq[4:12]),item["start_mse"])
        measured[key] = float(item["global_mse"])
        near(sum(int(x["alt_steps"]) for x in branches),item["alt_steps"])
        near(sum(int(x["fork"]) for x in branches),item["forks"])
        near(len(branches),item["choices"])
        near(sum(bool(x["effect"]) for x in branches),item["completed"])
        for x in branches:
            selected = x["VOI"]=="1" and int(x["available"])>=48
            if selected:
                selected = selected and float(x["energy_left"])>=float(x["estimated_j"])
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
    for name in ("RESET-META","TIMER-META","RETURN-META","EARLY-RETURN-META","CAUSAL-RETURN-META"):
        seq = [r for key,rows in cycles.items() if key[-1]==name for r in rows]
        early = mean(float(r["mse"]) for r in seq if 5<=int(r["cycle"])<=32)
        late = [mean(float(r["mse"]) for r in seq if int(r["cycle"])==c) for c in range(33,38)]
        print(name,"MSE 5-32",round(early,6),"33-37",[round(x,6) for x in late])
        for empty in (True,False):
            sub = [float(rows[0]["tail"]) for key,rows in costs.items()
                   if key[-1]==name and (int(rows[0]["exhausted"])>0)==empty]
            if sub:
                print(name,"esaurimento",empty,len(sub),round(mean(sub),6))
    damage = {}
    for key,v in measured.items():
        s,f,g = key
        damage[key] = max(0.,v-measured[s,f,"RESET-META"])
        near(damage[key],costs[key][0]["harm"])
        near(int(damage[key]>0),costs[key][0]["harmed"])
    def late(seed,method):
        return mean(float(x["mse"]) for x in cycles[seed,"STR",method][27:])
    diff = [late(s,"CAUSAL-RETURN-META")-late(s,"RESET-META") for s in range(3701,3711)]
    for s in range(3701,3711):
        subset = [k for k in range(3701,3711) if k!=s]
        near(results["omit_return"][str(s)],sum(late(k,"CAUSAL-RETURN-META") for k in subset)/
             sum(late(k,"RESET-META") for k in subset)-1)
    count = sum(abs(sum(v))>=abs(sum(diff))-1e-13 for v in product(*[(x,-x) for x in diff]))
    test = results["return_vs_reset"]["CAUSAL-RETURN-META"]
    near(test["delta"],mean(diff))
    near(test["p"],count/1024)
    print("Test indipendente",count,"/ 1024")
    actions = grouped("interventi")
    assert set(actions)==set(costs)
    weighted = defaultdict(list)
    for key,windows in actions.items():
        assert [int(w["start"]) for w in windows]==list(range(1,37,3))
        item = costs[key][0]
        near(item["before34"],mean(float(r["mse"]) for r in cycles[key][27:33]))
        near(item["from34"],mean(float(r["mse"]) for r in cycles[key][33:37]))
        near(item["changed_at_wake"],sum(int(w["changed"]) for w in windows if w["start"]==w["wake"]))
        for field,lo in [("first_a",7),("middle_b",17),("return_a",27)]:
            near(item[field],mean(float(r["mse"]) for r in cycles[key][lo:lo+10]))
        for w in windows:
            previous = float(w["prior"])
            near(w["prior_p"],.75 if previous>0 else .25 if previous<0 else .5)
            changed = int(float(w["draw"])<float(w["prior_p"]))!=int(w["release"])
            near(w["changed"],int(changed))
            if int(w["start"]) not in [int(w["sleep"]),int(w["wake"])]:
                near(w["value"],previous)
            p = float(w["p"])
            a = int(w["release"])
            assert a==int(float(w["draw"])<p)
            score = float(w["value"])
            assert p==(.75 if score>0 else .25 if score<0 else .5)
            predictions = [float(w[k])/(p if a else p-1) for k in ("u1","u2","u3")]
            near(mean(predictions),w["target"])
            weighted[key[-1]].append(predictions+[mean(predictions)])
    sources = grouped("memoria")
    assert set(sources)==set(costs)
    for (seed,flow,g),items in sources.items():
        assert len(items)==1
        src = items[0]
        key = seed,flow,g
        found,sleep,wake = [int(src[f]) for f in ("found","sleep","wake")]
        assert not found or found>=7 and src["motif"] in ("012","021")
        assert not sleep or 0<found<sleep
        assert not wake or 0<sleep<wake
        assert not wake or g in ("TIMER-META","RETURN-META","EARLY-RETURN-META","CAUSAL-RETURN-META")
        if g=="TIMER-META":
            assert wake==(sleep+9 if sleep and sleep<=25 else 0)
        for field in ("probe_steps","probe_j"):
            near(costs[key][0][field],sum(float(w[field]) for w in actions[key]))
        near(src["windows"],(sleep-1)//3 if sleep else 0)
        assert src["latency"]==(str(wake-28) if wake and flow=="STR" else "")
        near(costs[key][0]["recognized"],int(18<=sleep<=27 and 28<=wake<=31))
        near(costs[key][0]["awakened"],int(bool(wake)))
        for w in actions[key]:
            c = int(w["start"])
            for field in ("found","sleep","wake"):
                near(w[field],int(src[field]) if int(src[field])<=c else 0)
            near(w["dormant"],int(g in ("TIMER-META","RETURN-META","EARLY-RETURN-META","CAUSAL-RETURN-META") and 0<sleep<=c and (not wake or c<wake)))
            if w["posterior"]:
                assert g in ("EARLY-RETURN-META","CAUSAL-RETURN-META") and 0<sleep<c
                candidate = float(w["posterior"])>=.8
                if g=="EARLY-RETURN-META":
                    assert (c==wake)==candidate
                else:
                    assert bool(w["gain"])==candidate
                    if candidate:
                        assert (c==wake)==(float(w["gain"])>0)
                        saved = float(w["saved"])
                        near(w["delta"],(.25 if saved<0 else .75 if saved>0 else .5)-float(w["prior_p"]))
                        if c==wake:
                            near(w["value"],saved)
                        if not int(w["probe_steps"]):
                            near(w["gain"],0)
                            near(w["audit"],0)
            if c==sleep:
                near(w["value"],0.)
    for g,v in weighted.items():
        assert len(v)==240
        flat = [a for key,seq in actions.items() if key[-1]==g for a in seq]
        profile = results["interventions"][g]
        probes = [w for w in flat if int(w["probe_steps"])]
        near(profile["candidates"],sum(bool(w["saved"]) for w in flat))
        near(profile["tested"],len(probes))
        near(profile["accepted"],sum(float(w["gain"])>0 for w in probes))
        near(profile["confirmed"],sum(min(float(w["gain"]),float(w["audit"]))>0 for w in probes))
        near(profile["concordant"],sum(float(w["gain"])*float(w["audit"])>0 for w in probes))
        near(profile["suspensions"],sum(w["sleep"]==w["start"] for w in flat))
        near(profile["reactivations"],sum(w["wake"]==w["start"] for w in flat))
        near(profile["dormant_windows"],sum(int(w["dormant"]) for w in flat))
        near(profile["changed_on_wake"],sum(int(w["changed"]) for w in flat if w["wake"]==w["start"]))
        for name,series in zip(("first","second","third","window"),zip(*v)):
            near(results["interventions"][g][name]["mean"],mean(series))
        for baseline in ("RETURN-META","RESET-META","EARLY-RETURN-META"):
            count = 0
            for (s,f,m),seq in actions.items():
                if m==g:
                    for a,b in zip(seq,actions[s,f,baseline]):
                        assert a["draw"]==b["draw"]
                        count += int(a["release"]!=b["release"])
            near(count,results["interventions"][g]["different_"+baseline])
    for g,stats in results["diagnostics"].items():
        energy = [float(rows[0]["joules"]) for key,rows in costs.items() if key[-1]==g]
        watts = [float(a["power_w"]) for key,rows in cycles.items() if key[-1]==g for a in rows]
        near(stats["median_j"],median(energy))
        near(stats["above250"],sum(v>250 for v in energy))
        near(stats["median_w"],median(watts))
        near(stats["max_w"],max(watts))
    for group,stats in results["gates"].items():
        rows = [x for key,seq in forks.items() if key[-1]==group for x in seq]
        near(stats["opened"],sum(int(x["fork"]) for x in rows))
        near(stats["low_value"],sum(1-int(x["VOI"]) for x in rows))
        near(stats["both"]+stats["steps_only"],sum(int(x["VOI"]) and int(x["available"])<48 for x in rows))
        near(stats["both"]+stats["energy_only"],sum(int(x["VOI"]) and bool(x["energy_left"]) and
             float(x["energy_left"])<float(x["estimated_j"]) for x in rows))
        near(sum(stats.values()),len(rows))
    for label,offset in [("01-10",0),("11-20",10)]:
        for g,stats in results["block_halves"][label].items():
            subset_rows = [rows[0] for (_,_,method),rows in costs.items() if method==g][offset:offset+10]
            assert len(subset_rows)==10
            for key,avg in stats.items():
                near(avg,mean(float(row[key]) for row in subset_rows))
    for group,part in results["leave_one_seed_out"].items():
        for k,rates in part.items():
            for seed,rate in rates.items():
                def subset(g):
                    return mean(float(rows[0][k]) for (s,_,method),rows in costs.items()
                                if s!=int(seed) and method==g)
                ref = subset("RESET-META")
                if ref:
                    near(rate,subset(group)/ref-1)
                else:
                    assert rate is None
    for group,part in results["ALL"].items():
        for k,v in part["mean"].items():
            near(v,mean(float(row[0][k]) for (_,_,g),row in costs.items() if g==group))


if __name__=="__main__":
    validate()
