"""Riserva calcolata prima delle osservazioni del ciclo corrente."""
from math import floor
import random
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
        self.rng = random.Random(340000+2*seed+int(flow=="IID"))
        self.temporal_local = np.eye(3)
        self.temporal_vector = np.zeros(3)
        self.signals = []
        self.saved = None
        self.source = dict(motif=None,found=0,sleep=0,wake=0,count=0)
        super().__init__("VOI",branch_j/visit_j)

    @staticmethod
    def probability(v):
        return .75 if v>0 else .25 if v<0 else .5

    def recall(self,c,prior,probe):
        self.posterior = self.diagnosis = None
        state = self.source
        recent = self.signals[-5:]
        motif = None
        if len(recent)==5 and None not in recent and len(set(recent[:3]))==3 and recent[:2]==recent[3:]:
            a = recent[:3]
            motif = min(a[i:]+a[:i] for i in range(3))
        if not state["found"]:
            if motif:
                state.update(found=c,motif=motif)
        elif not state["sleep"]:
            if recent[-1] is not None and len(set(recent[-3:]))==1:
                state.update(sleep=c,count=(c-1)//3)
                if self.name!="RESET-META":
                    self.saved = self.temporal_local.copy(),self.temporal_vector.copy()
                self.temporal_local,self.temporal_vector = np.eye(3),np.zeros(3)
        elif self.saved is not None:
            accept = False
            if self.name in ("EARLY-RETURN-META","CAUSAL-RETURN-META") and None not in recent[-3:]:
                order = state["motif"]
                likelihood = 1.
                for a,b in zip(recent[-3:-1],recent[-2:]):
                    likelihood *= .9 if order[(order.index(a)+1)%3]==b else .05
                self.posterior = likelihood/(likelihood+1/9)
                if self.posterior>=.8:
                    accept = True
                    if self.name=="CAUSAL-RETURN-META":
                        saved = float(self.x@np.linalg.solve(*self.saved))
                        self.diagnosis = probe(self.probability(saved)-self.probability(prior))
                        self.diagnosis["saved"] = saved
                        accept = self.diagnosis["gain"]>0
            if (accept or self.name=="TIMER-META" and c-state["sleep"]==9 or
                self.name=="RETURN-META" and motif==state["motif"]):
                state["wake"] = c
                self.temporal_local,self.temporal_vector = self.saved
                self.saved = None

    def assign(self,c,probe):
        if (c-1)%3==0:
            slack = (LIMIT-self.used-56*(38-c))/224
            self.x = np.array([1.,(c-1)/36,max(-1,min(1,slack))])
            def predict():
                return float(self.x@np.linalg.solve(self.temporal_local,self.temporal_vector))
            prior = predict()
            self.recall(c,prior,probe)
            value = predict()
            p = self.probability(value)
            draw = self.rng.random()
            self.assignment = dict(posterior=self.posterior,state=self.source.copy(),prior=prior,dormant=self.saved is not None,
                                   x=self.x.tolist(),value=value,p=p,draw=draw,action=int(draw<p))
            self.rewards = []
        return self.assignment.copy()

    def start_cycle(self,c,n,spent,probe):
        self.remaining = n
        self.begin = self.used
        self.opened = self.limited = 0
        self.c = c
        self.losses = []
        info = self.assign(c,probe) if c<=36 else None
        release = bool(info and info["action"] and c%3)
        rate = 48 if release else 56
        self.energy = 3.5 if release else 4.
        future = max(0,min(LIMIT-self.used-8*n,8*floor(rate*(37-c)/8)))
        self.future = future if self.planning else 0
        self.balance = TARGET-spent-(38-c)*self.energy
        self.plan = dict(assignment=info,rate=rate,demand=self.demand,forecast_j=self.energy,future=self.future,
                         future_j=(37-c)*self.energy if self.planning else 0)

        if c<=36 and c%3==1 and self.diagnosis is not None:
            self.plan["probe"] = self.diagnosis

    def visit34(self,k,c,row,allowed,pred,q,ratio,support):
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
        self.signals.append(obs)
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
                self.temporal_local += np.outer(self.x,self.x)
                self.temporal_vector += self.x*y
