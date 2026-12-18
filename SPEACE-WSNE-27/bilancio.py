"""Audit del tetto, del costo stimato, dei crediti e degli arresti."""
from math import isclose


def check_run(r,base,unit):
    home = r["group"]=="HOME-VOI"
    capped = home or r["group"]=="CAP"
    used = wallet = 0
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
        for a in visits:
            assert a["used_before"]==used and a["wallet_before"]==wallet
            assert isclose(a["cost_j"],cost,abs_tol=1e-10)
            left = 2240-used if capped else 48
            assert 0<=a["maximum"]==min(24,left)
            gate = a.get("gate")
            if home and gate and not gate["open"]:
                wallet = min(32,wallet+8)
            assert ("timing" in a)==("alternative" in a)
            if "timing" in a:
                t0,t1,t2,t3 = a["timing"]
                assert stamp<=t0<t1<=t2<t3<=control[1] and left>=48
                timings.append((t1-t0)+(t3-t2))
                stamp = t3
            offer = bool(home and wallet>=8 and a["eligible"] and not gate and
                         (a["k"]>=3 or min(a["scores"])>=.004) and
                         cycle["budget"]["balance"]>=0 and left>=48)
            assert a["redirect"]==offer
            checks = a["checks"]
            steps,extra,n = 0,0,0
            while steps<a["maximum"]:
                if a["eligible"]:
                    mean,se = checks[n]
                    assert mean>=0 and se>=0
                    n += 1
                    if mean+2*se<=.01:
                        extra = 8 if offer else 0
                        steps += extra
                        break
                steps += 8
            assert n==len(checks) and steps==a["steps"] and extra==a["reassigned"]
            if not steps:
                assert not a["save"] and a["train8"]==a["train_after"]
            wallet -= extra
            used += steps+a.get("alternative",{}).get("steps",0)
            assert not capped or used<=2240
        before = cost
        sample = power*sum(timings)/len(timings) if timings else None
        if home and timings:
            cost = (3*cost+min(4*base,max(.1*base,sample)))/4
        assert isclose(cost,cycle["cost_after"],abs_tol=1e-10)
        logs.append([r["seed"],r["flow"],r["group"],c,used,wallet,
                     sum(a["reassigned"] for a in visits),sum(a["maximum"]<24 for a in visits),
                     len(timings),sum(timings),power,sample,before,cost])
        start = end
    return logs
