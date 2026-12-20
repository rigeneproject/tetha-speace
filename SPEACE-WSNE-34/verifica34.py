"""Ricostruzione delle scelte da una regressione batch e dalla normale standard."""
from statistics import NormalDist
from math import sqrt
import numpy as np
from verifica24 import Audit
from verifica25 import fit,check_state
from verifica_energia import audit


def evaluate(records,x):
    M,v = fit(records)
    return float(x@np.linalg.solve(M,v))


def tests(records,x,margin,relative_cost):
    M,_ = fit(records)
    h = float(x@np.linalg.inv(M)@x)
    sigma = .03*sqrt(h)
    normal = NormalDist(0.,sigma*sqrt(h/(1+h)))
    m = abs(margin)
    evsi = normal.variance*normal.pdf(m)-m*normal.cdf(-m)
    cost = relative_cost/(200*max(.2,x[-1]))
    return dict(h=h,uncertainty=sigma,value=evsi,cost=cost,CF=True,UNC=h>=1,VOI=evsi>cost)


class GateAudit(Audit):
    def __init__(self,r,relative_cost):
        super().__init__(r["seed"],r["flow"],r["group"])
        self.relative_cost = relative_cost
        self.effects = []
        check_state(r["opening"],[])

    def step(self,a,allowed,prob,q,ratio):
        k,c = a["k"],a["c"]
        active = self.group in ("RESET-META","TIMER-META","RETURN-META","EARLY-RETURN-META","CAUSAL-RETURN-META")
        assert ("gate" in a)==("estimate" in a)==(active and "decision" in a)
        if not active:
            assert all(key not in a for key in ("expired","effect","alternative"))
            return super().step(a,allowed,prob,q,ratio)
        assert "feedback" not in a
        due = k in self.pending and c-self.pending[k][0]>=3
        assert ("effect" in a)==bool(due and self.pending[k][2]["fork"])
        assert ("expired" in a)==bool(due and not self.pending[k][2]["fork"])
        if due:
            start,x,r = self.pending.pop(k)
            assert 3<=c-start<=6
            r["end"] = c
            if r["fork"]:
                prior,arm,losses,b,observed = a["effect"]
                assert prior==start and r["action"]==arm
                assert len(losses)==2 and all(np.isfinite(v) and v>=0 for v in losses)
                assert b==min(1.,losses[0]/.05)-min(1.,losses[1]/.05)
                assert observed==x[2]-min(1.,min(a["scores"])/.05)
                if r["auto_steps"]==24:
                    assert losses[0]==losses[1]
                before = evaluate(self.history,x)
                self.history.append((x,b))
                after = evaluate(self.history,x)
                r.update(auto_mse=losses[0],full_mse=losses[1],effect=b,observed=observed,
                         flip=int((before>r["price"])!=(after>r["price"])))
            else:
                assert a["expired"]==start
        choice = k>=3 and allowed and a["age"]>=2 and k not in self.pending
        assert ("decision" in a)==choice
        if not choice:
            assert "alternative" not in a
            return False
        action,x = a["decision"]
        np.testing.assert_allclose(x,[1,k-3,min(1.,min(a["scores"])/.05),a["hazard"],prob,q],
                                   atol=1e-11,rtol=0)
        price = .05*max(0.,ratio-x[-1])
        score = evaluate(self.history,x)
        n,predicted,charged = a["estimate"]
        assert n==len(self.history) and abs(score-predicted)<1e-11 and price==charged
        assert action==int(score>price)
        expected = tests(self.history,x,score-price,self.relative_cost)
        gate = a["gate"]
        expected["open"] = bool(expected["VOI"] and a["available"]>=48 and
                                (a["energy_left"]>=a["cost_j"]))
        assert set(gate)==set(expected)
        for key,val in expected.items():
            assert abs(gate[key]-val)<1e-11
        fork = expected["open"]
        assert ("alternative" in a)==fork
        record = dict(seed=self.prefix[0],flow=self.prefix[1],group=self.group,task=k,
                      decision=c,action=action,n=n,score=predicted,price=price,quota=x[-1],
                      fork=int(fork),available=a["available"],energy_left=a["energy_left"],estimated_j=a["cost_j"],used_before=a["used_before"],steps=a["steps"],alt_steps=0,
                      **{key:gate[key] for key in ("h","uncertainty","value","cost")},
                      UNC=int(gate["UNC"]),VOI=int(gate["VOI"]))
        if fork:
            alt = a["alternative"]
            assert alt["eligible"]==bool(action) and a["eligible"]!=alt["eligible"]
            audit(alt,"AUTO")
            for field in ("train_before","active","protected","alarm","threshold","release"):
                assert a[field]==alt[field]
            if a["steps"]==alt["steps"]:
                assert a["train_after"]==alt["train_after"]
            record.update(alt_steps=alt["steps"],auto_steps=alt["steps"] if action else a["steps"])
        self.effects.append(record)
        self.pending[k] = (c,x,record)
        return bool(action)

    def finish(self,r):
        check_state(r["closing"],self.history if self.effects else [])
        if self.group not in ("RESET-META","TIMER-META","RETURN-META","EARLY-RETURN-META","CAUSAL-RETURN-META"):
            assert not r["skipped"]
            return super().finish(r)
        for f,name in [(1,"pending"),(0,"skipped")]:
            assert sorted(k for k,(_,_,rec) in self.pending.items() if rec["fork"]==f)==r[name]
        assert len(self.history)==sum("effect" in e for e in self.effects)
        return []
