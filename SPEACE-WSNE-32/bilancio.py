"""Audit del tetto, del costo stimato, delle riserve e degli arresti."""
from math import isclose,exp
import gzip, json, random
from pathlib import Path
from functools import lru_cache
import numpy as np


@lru_cache(maxsize=1)
def archive():
    # Ricostruzione dalla telemetria originale, indipendente dal CSV importato.
    data = {}
    folder = Path(__file__).resolve().parents[1]/"SPEACE-WSNE-30"/"blocchi"
    for path in sorted(folder.glob("*.json.gz")):
        with gzip.open(path,"rt") as src:
            r = next(v for v in json.load(src)["runs"] if v["group"]=="META")
        windows = []
        for c in range(0,36,3):
            records = [v["plan"]["assignment"] for v in r["cycles"][c:c+3]]
            a = records[0]
            y = sum(t["utility"] for t in records)/3/(a["p"] if a["action"] else a["p"]-1)
            assert isclose(records[2]["target"],y,abs_tol=1e-12)
            windows.append((a["x"],y))
        data[r["seed"],r["flow"]] = windows,[a["obs"] for a in r["cycles"]]
    assert len(data)==20
    return data


def check_run(r,base,unit):
    group = r["group"]
    planning = True
    rng = random.Random(320000+2*r["seed"]+int(r["flow"]=="IID"))
    history = []
    src = r["source"]
    prior = []
    score = 0.
    low = 0
    dropped = False
    if group not in ("RANDOM","LOCAL-META"):
        assert src["seed"]==r["seed"]-200 and src["flow"]!=r["flow"]
        prior,signals = archive()[src["seed"],src["flow"]]
        assert src["obs"]==signals
        X,Y = map(np.array,zip(*prior))
        assert np.allclose(src["design"],np.eye(3)+X.T@X,atol=1e-12,rtol=0)
        assert np.allclose(src["response"],X.T@Y,atol=1e-12,rtol=0)
    else:
        assert src is None
    used = 0
    demand,forecast = 60.,4.
    cost = base
    start = r["initial"]
    logs = []
    for cycle in r["cycles"]:
        control,end = cycle["control"],cycle["end"]
        assert start[0]<=control[0]<=end[0] and start[1]<control[1]<=end[1]
        power = (control[0]-start[0])/(control[1]-start[1])/1000
        stamp = start[1]
        c = cycle["c"]
        timings = []
        visits = [a for a in r["rows"] if a["c"]==c]
        n = len(visits)
        plan = cycle["plan"]
        info = plan["assignment"]
        assert (info is not None)==(c<=36)
        rate = 56
        assert type(cycle["mw"]) is int and cycle["mw"]>=0
        forecast = 4.
        if info is not None:
            if c%3==1:
                x = [1.,(c-1)/36,max(-1,min(1,(2240-used-56*(38-c))/224))]
                weight = float(group=="TRANSFER-META" or group=="REVERSIBLE-META" and not dropped
                               or group=="COUNTERFACTUAL-META" and score>0)
                frozen = dropped,score
                def fit(w):
                    X = [a for a,_ in history]+np.eye(3).tolist()+[np.sqrt(w)*np.array(a) for a,_ in prior]
                    Y = [b for _,b in history]+[0.]*3+[np.sqrt(w)*b for _,b in prior]
                    return float(np.dot(x,np.linalg.lstsq(X,Y,rcond=None)[0]))
                value,local,full = fit(weight),fit(0.),fit(1.)
                draw = rng.random()
                p = .75 if value>0 else .25 if value<0 else .5
                action = int(draw<p)
                rewards = []
            assert info["dropped"]==frozen[0]
            for key,expected in [("local",local),("full",full),("score",frozen[1]),("weight",weight)]:
                assert isclose(info[key],expected,rel_tol=0,abs_tol=1e-10),key
            assert info["x"]==x and info["draw"]==draw and info["p"]==p
            assert info["action"]==action and isclose(info["value"],value,abs_tol=1e-10)
            assert ("target" in info)==(c%3==0)
            if action and c%3:
                rate,forecast = 48,3.5
        assert rate==plan["rate"]
        reserve = max(0,min(2240-used-8*n,int((37-c)*rate/8)*8)) if planning else 0
        begin = used
        assert plan["future"]==reserve and plan["forecast_j"]==forecast
        assert plan["future_j"]==((37-c)*forecast if planning else 0)
        assert plan["demand"]==demand
        spent = (start[0]-r["initial"][0])/1000
        for i,a in enumerate(visits):
            assert a["used_before"]==used
            assert isclose(a["cost_j"],cost,abs_tol=1e-10)
            left = 2240-used
            if planning:
                left = max(0,left-reserve-8*(n-1-i))
                expected = 159.246638-spent-plan["future_j"]-forecast-len(timings)*cost
                assert isclose(expected,a["energy_left"],abs_tol=1e-10)
            else:
                assert a["energy_left"] is None
            assert left==a["available"] and a["maximum"]==min(24,left)
            assert ("timing" in a)==("alternative" in a)
            if "timing" in a:
                t0,t1,t2,t3 = a["timing"]
                assert stamp<=t0<t1<=t2<t3<=control[1] and left>=48
                timings.append((t1-t0)+(t3-t2))
                stamp = t3
            assert not a["redirect"] and not a["reassigned"]
            checks = a["checks"]
            steps,count = 0,0
            while steps<a["maximum"]:
                if a["eligible"]:
                    mean,se = checks[count]
                    assert mean>=0 and se>=0
                    count += 1
                    if mean+2*se<=.01:
                        break
                steps += 8
            assert count==len(checks) and steps==a["steps"]
            if not steps:
                assert not a["save"] and a["train8"]==a["train_after"]
            used += steps+a.get("alternative",{}).get("steps",0)
            assert used<=2240
        before = cost
        sample = power*sum(timings)/len(timings) if timings else None
        assert isclose(cost,cycle["cost_after"],abs_tol=1e-10)
        y = min(120,used-begin+8*sum(a["steps"]==a["maximum"]<24 for a in visits))
        j = (control[0]-start[0])/1000
        probe = plan.get("probe")
        delta = 0
        if c<=36 and c%3==1 and group in ("COUNTERFACTUAL-META","REVERSIBLE-META"):
            delta = (int(np.sign(full))-int(np.sign(local)))/4
        def caps(rate):
            extra = max(0,2240-begin-rate*(37-c)-8*n)
            return [min(24,8+max(0,extra-16*i)) for i in range(n)]
        arms = [caps(56),caps(48)]
        assert bool(probe)==bool(delta and arms[0]!=arms[1])
        if probe:
            assert probe["arms"]==arms and probe["delta"]==delta
            times = [start,probe["start"],probe["ready"],control,probe["resume"],probe["stop"],end]
            assert all(a[0]<=b[0] and a[1]<b[1] for a,b in zip(times,times[1:]))
            j = (control[0]-start[0]-probe["ready"][0]+probe["start"][0])/1000
            losses = np.asarray(probe["losses"])
            assert losses.shape==(2,n) and np.isfinite(losses).all() and losses.min()>=0
            gain = delta*sum(losses[0]-losses[1])/n
            assert isclose(gain,probe["gain"],abs_tol=1e-14)
            if gain:
                if group=="COUNTERFACTUAL-META":
                    score = gain
                else:
                    score = (gain+score)/2
                    if abs(score)>1e-5:
                        dropped = score<0
        assert plan["sample"]==y and plan["observed_j"]==j
        logs.append([r["seed"],r["flow"],r["group"],c,used,reserve,plan["future_j"],
                     sum(a["maximum"]<24 for a in visits),len(timings),sum(timings),
                     power,sample,before,cost,demand,y,forecast,j])
        if info is not None:
            loss = sum(min(1,a["train_after"]/.05) for a in visits)/n
            reward = .25-loss-(used-begin)/1200-j/80
            assert isclose(info["utility"],reward,abs_tol=1e-12)
            rewards.append(reward)
            if c%3==0:
                target = sum(rewards)/3/(p if action else p-1)
                assert isclose(info["target"],target,abs_tol=1e-12)
                if group!="RANDOM":
                    history.append((x,target))
        start = end
    return logs
