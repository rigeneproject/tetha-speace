"""Audit del tetto, del costo stimato, delle riserve e degli arresti."""
from math import isclose


def check_run(r,base,unit):
    home = r["group"]=="PRED-HOME"
    planning = home or r["group"]=="RESERVE"
    capped = planning or r["group"]=="CAP"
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
        rate = max(40,min(56,.9*demand)) if home else 56
        reserve = max(0,min(2240-used-8*n,int((37-c)*rate/8)*8)) if planning else 0
        plan = cycle["plan"]
        begin = used
        assert plan["future"]==reserve and plan["forecast_j"]==forecast
        assert plan["future_j"]==((37-c)*forecast if planning else 0)
        assert plan["demand"]==demand
        spent = (start[0]-r["initial"][0])/1000
        for i,a in enumerate(visits):
            assert a["used_before"]==used
            assert isclose(a["cost_j"],cost,abs_tol=1e-10)
            left = 2240-used if capped else 48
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
            assert not capped or used<=2240
        before = cost
        sample = power*sum(timings)/len(timings) if timings else None
        if home and timings:
            cost = (3*cost+min(4*base,max(.1*base,sample)))/4
        assert isclose(cost,cycle["cost_after"],abs_tol=1e-10)
        y = min(120,used-begin+8*sum(a["steps"]==a["maximum"]<24 for a in visits))
        j = (control[0]-start[0])/1000
        assert plan["sample"]==y and plan["observed_j"]==j
        logs.append([r["seed"],r["flow"],r["group"],c,used,reserve,plan["future_j"],
                     sum(a["maximum"]<24 for a in visits),len(timings),sum(timings),
                     power,sample,before,cost,demand,y,forecast,j])
        if home:
            demand = (3*demand+y)/4
            forecast = (3*forecast+min(6,max(2,j)))/4
        start = end
    return logs
