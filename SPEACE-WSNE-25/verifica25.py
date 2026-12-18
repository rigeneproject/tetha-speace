"""Audit indipendente dei due rami e della regressione da tutti gli esiti maturati."""
import numpy as np
from verifica24 import Audit
from verifica_energia import audit


def fit(records):
    X = np.array([x for x,y in records]).reshape(-1,6)
    y = np.array([y for x,y in records])
    return np.eye(6)+X.T@X,X.T@y


def check_state(state,records):
    assert set(state)=={"M","v","n"} and state["n"]==len(records)
    M,v = fit(records)
    np.testing.assert_allclose(state["M"],M,atol=1e-11,rtol=0)
    np.testing.assert_allclose(state["v"],v,atol=1e-11,rtol=0)


class TransferAudit(Audit):
    def __init__(self,r,source):
        super().__init__(r["seed"],r["flow"],r["group"])
        self.prior = source
        self.effects = []
        check_state(r["opening"],source)

    def step(self,a,allowed,prob,q,ratio):
        k,c = a["k"],a["c"]
        active = self.group in ("CF","PERSIST")
        choice = active and k>=3 and allowed and a["age"]>=2
        due = k in self.pending and c-self.pending[k][0]>=3
        assert ("effect" in a)==(active and due)
        assert ("alternative" in a)==("estimate" in a)==(active and "decision" in a)
        if not active:
            return super().step(a,allowed,prob,q,ratio)
        assert "feedback" not in a
        error = min(1.,min(a["scores"])/.05)
        if due:
            start,action,x,record = self.pending.pop(k)
            prior,arm,losses,benefit,observed = a["effect"]
            assert prior==start and action==arm and 3<=c-start<=6
            assert len(losses)==2 and all(np.isfinite(v) and v>=0 for v in losses)
            assert benefit==min(1.,losses[0]/.05)-min(1.,losses[1]/.05)
            assert observed==x[2]-error
            if record["auto_steps"]==24:
                assert losses[0]==losses[1]
            record.update(outcome=c,auto_mse=losses[0],full_mse=losses[1],
                          effect=benefit,observed=observed)
            self.history.append((x,benefit))
        assert ("decision" in a)==(choice and k not in self.pending)
        if "decision" not in a:
            return False
        action,x = a["decision"]
        np.testing.assert_allclose(x,[1,k-3,error,a["hazard"],prob,q],atol=1e-12,rtol=0)
        def estimate(records):
            M,v = fit(records)
            return float(x@np.linalg.solve(M,v))
        records = self.prior+self.history
        assert abs(q-x[5])<1e-10
        price = .05*max(0.,ratio-x[5])
        score = estimate(records)
        cold = estimate(self.history)
        n,predicted,charged = a["estimate"]
        assert n==len(records) and abs(score-predicted)<1e-11 and abs(price-charged)<1e-12
        assert action==int(score>price)
        alt = a["alternative"]
        assert alt["eligible"]==bool(action) and a["eligible"]!=alt["eligible"]
        audit(alt,"AUTO")
        for field in ("train_before","active","protected","alarm","threshold","release"):
            assert a[field]==alt[field]
        if a["steps"]==alt["steps"]:
            assert a["train_after"]==alt["train_after"]
        record = dict(seed=self.prefix[0],flow=self.prefix[1],group=self.group,task=k,
                      decision=c,action=action,n=n,score=predicted,price=price,
                      cold_score=round(cold,10),cold_action=int(cold>price),auto_steps=alt["steps"] if action else a["steps"],
                      alternative_steps=alt["steps"])
        self.effects.append(record)
        self.pending[k] = (c,action,x,record)
        return bool(action)

    def finish(self,r):
        if self.group not in ("CF","PERSIST"):
            check_state(r["closing"],[])
            return super().finish(r)
        check_state(r["closing"],self.prior+self.history)
        assert sorted(self.pending)==r["pending"]
        assert len(self.history)+len(self.pending)==len(self.effects)
        return []
