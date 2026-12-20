"""Audit del tetto, del costo stimato, delle riserve e degli arresti."""
from math import isclose
import random
import numpy as np


def check_run(r,base,unit):
    group = r["group"]
    planning = True
    rng = random.Random(340000+2*r["seed"]+int(r["flow"]=="IID"))
    history = []
    found = sleep = wake = windows = 0
    motif = stored = None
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
        expected_probe = False
        if info is not None:
            if c%3==1:
                x = [1.,(c-1)/36,max(-1,min(1,(2240-used-56*(38-c))/224))]
                def fit(data):
                    X = [a for a,_ in data]+np.eye(3).tolist()
                    Y = [b for _,b in data]+[0.]*3
                    return float(np.dot(x,np.linalg.lstsq(X,Y,rcond=None)[0]))
                prior = fit(history)
                posterior = None
                if c>=6:
                    a,b,d,e,f = [z["obs"] for z in r["cycles"][c-6:c-1]]
                    candidate = None
                    if a==e and b==f and {a,b,d}=={0,1,2}:
                        candidate = [0,1,2] if (b-a)%3==1 else [0,2,1]
                    if not found and candidate:
                        found,motif = c,candidate
                    elif found and not sleep and d==e==f and d is not None:
                        sleep,windows = c,len(history)
                        if group!="RESET-META":
                            stored = history
                        history = []
                    elif stored is not None:
                        accept = group=="RETURN-META" and candidate==motif or group=="TIMER-META" and c==sleep+9
                        if group in ("CAUSAL-RETURN-META","EARLY-RETURN-META") and None not in (d,e,f):
                            matches = sum((y-z)%3==motif[1] for z,y in [(d,e),(e,f)])
                            odds = 9*.9**matches*.05**(2-matches)
                            posterior = odds/(1+odds)
                            accept = posterior>=.8
                            if accept and group=="CAUSAL-RETURN-META":
                                expected_probe = True
                                q = plan.get("probe")
                                assert q and isclose(q["saved"],fit(stored),abs_tol=1e-10)
                                delta = (int(np.sign(fit(stored)))-int(np.sign(prior)))/4
                                assert q["delta"]==delta
                                def caps(rate):
                                    extra = max(0,2240-used-rate*(37-c)-8*n)
                                    return [min(24,8+max(0,extra-16*i)) for i in range(n)]
                                arms = [caps(56),caps(48)]
                                assert q["arms"]==arms
                                tested = bool(delta and arms[0]!=arms[1])
                                assert ("start" in q)==tested and ("end" in q)==tested
                                if tested:
                                    ts = [start,q["start"],q["end"],control]
                                    assert all(v[0]<=w[0] and v[1]<w[1] for v,w in zip(ts,ts[1:]))
                                for key in ("gain","audit"):
                                    assert (key+"_losses" in q)==tested
                                    if tested:
                                        losses = np.asarray(q[key+"_losses"])
                                        assert losses.shape==(2,n) and np.isfinite(losses).all() and losses.min()>=0
                                        assert isclose(q[key],delta*sum(losses[0]-losses[1])/n,abs_tol=1e-14)
                                    else:
                                        assert q[key]==0
                                accept = q["gain"]>0
                        if accept:
                            history,stored,wake = stored,None,c
                value = fit(history)
                draw = rng.random()
                p = .75 if value>0 else .25 if value<0 else .5
                action = int(draw<p)
                rewards = []
            state = dict(found=found,motif=motif,sleep=sleep,wake=wake,count=windows)
            if posterior is None:
                assert info["posterior"] is None
            else:
                assert isclose(info["posterior"],posterior,abs_tol=1e-12)
            assert info["state"]==state and info["dormant"]==(stored is not None)
            assert isclose(info["prior"],prior,rel_tol=0,abs_tol=1e-10)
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
        assert ('probe' in plan)==expected_probe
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
                history.append((x,target))
        start = end
    assert r['source']==state
    return logs
