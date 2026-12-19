"""Riserva calcolata prima delle osservazioni del ciclo corrente."""
from math import floor
import gzip, json, random
from math import exp
from pathlib import Path
import numpy as np
from selezione import Selective

LIMIT = 2240
TARGET = 159.246638


class Regulation(Selective):
    def __init__(self,group,branch_j,visit_j,seed,flow):
        self.name = group
        self.planning = True
        self.cost,self.unit = branch_j,visit_j
        self.used = 0
        self.demand,self.energy = 60.,4.
        self.rng = random.Random(310000+2*seed+int(flow=="IID"))
        self.design = np.eye(3)
        self.response = np.zeros(3)
        self.source = None
        self.temporal_local = np.eye(3)
        self.temporal_vector = np.zeros(3)
        self.temporal_history = []
        self.temporal_score = 0.
        self.temporal_bad = 0
        self.temporal_dropped = False
        if group!="RANDOM":
            regime = "STR" if flow=="IID" else "IID"
            blocks = [(s,f) for s in range(3301,3311) for f in ("STR","IID")]
            random.Random(202630).shuffle(blocks)
            index = 1+blocks.index((seed-100,regime))
            path = Path(__file__).resolve().parents[1]/"SPEACE-WSNE-30"/"blocchi"/f"{index:02}.json.gz"
            with gzip.open(path,"rt") as file:
                source = next(r for r in json.load(file)["runs"] if r["group"]=="META")
            assert (source["seed"],source["flow"])==(seed-100,regime)
            for cycle in source["cycles"][2:36:3]:
                v = cycle["plan"]["assignment"]
                x = np.array(v["x"])
                self.design += np.outer(x,x)
                self.response += x*v["target"]
            self.source = dict(seed=seed-100,flow=regime,design=self.design.tolist(),
                               response=self.response.tolist(),obs=[a["obs"] for a in source["cycles"]])
        super().__init__("VOI",branch_j/visit_j)

    def similarity(self):
        def signature(h):
            rec = [sum(a is not None and a==b for a,b in zip(h,h[d:]))/(len(h)-d) for d in (1,3)]
            return [h.count(None)/len(h),*rec]
        h = self.temporal_history[4:][-12:]
        if len(h)<4 or not self.source:
            return .5
        ref = self.source["obs"][:len(self.temporal_history)][4:][-12:]
        return exp(-2*sum(abs(a-b) for a,b in zip(signature(h),signature(ref))))

    def assign(self,c):
        if (c-1)%3==0:
            slack = (LIMIT-self.used-56*(38-c))/224
            self.x = np.array([1.,(c-1)/36,max(-1,min(1,slack))])
            sim = self.similarity()
            weight = {"RANDOM":0., "TRANSFER-META":1., "WEIGHTED-TRANSFER":sim,
                      "GATED-TRANSFER":float(self.temporal_score>0),
                      "AUTONOMOUS-META":0. if self.temporal_dropped else sim*max(0.,min(1.,1+self.temporal_score/.05))}[self.name]
            def predict(w):
                matrix = self.temporal_local+w*(self.design-np.eye(3))
                return float(self.x@np.linalg.solve(matrix,self.temporal_vector+w*self.response))
            value = predict(weight)
            p = .75 if value>0 else .25 if value<0 else .5
            draw = self.rng.random()
            self.assignment = dict(similarity=sim,weight=weight,score=self.temporal_score,dropped=self.temporal_dropped,
                                   local=predict(0.),full=predict(1.),x=self.x.tolist(),value=value,p=p,draw=draw,action=int(draw<p))
            self.rewards = []
        return self.assignment.copy()

    def start_cycle(self,c,n,spent):
        self.remaining = n
        self.begin = self.used
        self.opened = self.limited = 0
        self.c = c
        self.losses = []
        info = self.assign(c) if c<=36 else None
        release = bool(info and info["action"] and c%3)
        rate = 48 if release else 56
        self.energy = 3.5 if release else 4.
        future = max(0,min(LIMIT-self.used-8*n,8*floor(rate*(37-c)/8)))
        self.future = future if self.planning else 0
        self.balance = TARGET-spent-(38-c)*self.energy
        self.plan = dict(assignment=info,rate=rate,demand=self.demand,forecast_j=self.energy,future=self.future,
                         future_j=(37-c)*self.energy if self.planning else 0)

    def visit31(self,k,c,row,allowed,pred,q,ratio,support):
        left = LIMIT-self.used
        if self.planning:
            left = max(0,left-self.future-8*(self.remaining-1))
        energy = self.balance-self.opened*self.cost if self.planning else None
        row.update(used_before=self.used,available=left,cost_j=self.cost,energy_left=energy)
        self.relative_cost = self.cost/self.unit
        action = self.visit26(k,c,row,allowed,pred,q,ratio,support)
        if "gate" in row:
            gate = row["gate"]
            gate["open"] = gate[self.group] and left>=48 and (not self.planning or energy>=self.cost)
            if gate["open"]:
                self.opened += 1
            else:
                self.skipped[k] = c
        return action

    def charge(self,row):
        self.used += row["steps"]+row.get("alternative",{}).get("steps",0)
        self.remaining -= 1
        self.limited += int(row["steps"]==row["maximum"]<24)
        assert self.used<=LIMIT
        self.losses.append(min(1.,row["train_after"]/.05))

    def update(self,intervals,start,end,obs):
        self.temporal_history.append(obs)
        assert self.remaining==0 and len(intervals)==self.opened
        j = (end[0]-start[0])/1000
        sample = min(120,self.used-self.begin+8*self.limited)
        self.plan.update(sample=sample,observed_j=j)
        info = self.plan["assignment"]
        if info:
            u = .25-sum(self.losses)/len(self.losses)-.05*(self.used-self.begin)/60-.05*j/4
            info["utility"] = u
            self.rewards.append(u)
            if self.c%3==0:
                p = info["p"]
                y = sum(self.rewards)/3*(info["action"]-p)/(p*(1-p))
                info["target"] = y
                if self.name=="RANDOM":
                    return
                self.temporal_score = .7*self.temporal_score+.3*(abs(info["local"]-y)-abs(info["full"]-y))
                self.temporal_bad = self.temporal_bad+1 if self.temporal_score<=-.025 else 0
                if self.name=="AUTONOMOUS-META" and self.temporal_bad>=2:
                    self.temporal_dropped = True
                self.temporal_local += np.outer(self.x,self.x)
                self.temporal_vector += self.x*y
