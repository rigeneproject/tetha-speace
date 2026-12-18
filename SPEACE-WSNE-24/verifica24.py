"""Audit indipendente dei feedback e delle scelte, con regressione in forma batch."""
import numpy as np


class Audit:
    def __init__(self,seed,flow,group):
        self.prefix = [seed,flow,group]
        self.group = group
        self.pending = {}
        self.history = []
        self.feedback = []
        self.sensitivity = []

    def step(self,a,allowed,prob,q,ratio):
        k,c = a["k"],a["c"]
        active = k>=3 and self.group in ("DELAY","HIST","META")
        error = min(1.,min(a["scores"])/.05)
        due = k in self.pending and c-self.pending[k][0]>=3
        assert ("feedback" in a)==due
        if due:
            start,action,x = self.pending.pop(k)
            reward = x[2]-error
            assert a["feedback"]==[start,action,reward]
            self.history.append((k,action,x,reward))
            self.feedback.append(self.prefix+[k,start,c,action,x[2],error,reward])
        choice = active and allowed and k not in self.pending and a["age"]>=2
        assert ("decision" in a)==choice
        if not choice:
            return False
        action,x = a["decision"]
        np.testing.assert_allclose(x,[1,k-3,error,a["hazard"],prob,q],atol=1e-10,rtol=0)
        records = [(arm,y) for j,arm,_,y in self.history if j==k]
        if self.group=="DELAY":
            pick = 1 if not records else int(records[-1][0]==(records[-1][1]>0))
        elif self.group=="HIST":
            means = []
            for arm in (0,1):
                ys = [v for j,v in records if j==arm]
                means.append(sum(ys)/(len(ys)+1))
            pick = [1,0][len(records)] if len(records)<2 else int(means[1]>means[0])
        else:
            points = []
            for arm in (0,1):
                X = np.array([v for _,j,v,y in self.history if j==arm]).reshape(-1,6)
                Y = np.array([y for _,j,v,y in self.history if j==arm])
                inv = np.linalg.inv(np.eye(6)+X.T@X)
                points.append((x@inv@X.T@Y,np.sqrt(x@inv@x),arm*max(0,ratio-q)))
            def scores(alpha,price):
                return [m+alpha*u-price*z for m,u,z in points]
            ucb = scores(.15,.05)
            np.testing.assert_allclose(ucb,a["ucb"],atol=1e-10)
            pick = int(ucb[1]>ucb[0])
            assert abs(ucb[1]-ucb[0])>1e-11 or ucb[1]==ucb[0]
            self.sensitivity.append([int(np.argmax(scores(alpha,price)))!=pick
                                     for alpha,price in ((.075,.05),(.3,.05),(.15,0),(.15,.1))])
        assert action==pick
        self.pending[k] = (c,action,x)
        return bool(action)

    def finish(self,r):
        assert sorted(self.pending)==r["pending"]
        for k,(c,action,x) in self.pending.items():
            self.feedback.append(self.prefix+[k,c,"",action,x[2],"",""])
        assert len(self.feedback)==sum("decision" in a for a in r["rows"])
        return self.feedback


def power_bounds(block):
    points = []
    for (j0,t0),(j1,t1) in block:
        assert j1>j0 and t1-t0>=5
        points.append(((t1+t0)/2,(j1-j0)/(1000*(t1-t0))))
    return points


def energy_metrics(r,block,energy,seconds):
    (l,p),(h,q) = power_bounds(block)
    (j0,t0),(j1,t1) = r["initial"],r["cycles"][-1]["end"]
    assert block[0][1][1]<=t0<t1<=block[1][0][1]
    assert block[0][1][0]<=j0<j1<=block[1][0][0]
    assert j1-j0==energy.sum() and abs(t1-t0-seconds.sum())<1e-7
    baseline = p+(q-p)*((t1+t0)/2-l)/(h-l)
    return dict(idle_w=baseline,watts=(j1-j0)/1000/(t1-t0),
                net=(j1-j0)/1000-baseline*(t1-t0),empty=int(sum(energy==0)))
