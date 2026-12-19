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
        self.planning = group!="CAP"
        self.cost,self.unit = branch_j,visit_j
        self.used = 0
        self.demand,self.energy = 60.,4.
        self.rng = random.Random(290000+2*seed+int(flow=="IID"))
        self.design = np.eye(3)
        self.response = np.zeros(3)
        super().__init__("VOI",branch_j/visit_j)

    def assign(self,c):
        if (c-1)%3==0:
            slack = (LIMIT-self.used-56*(38-c))/224
            self.x = np.array([1.,(c-1)/36,max(-1,min(1,slack))])
            value = float(self.x@np.linalg.solve(self.design,self.response))
            p = .75 if value>0 else .25 if value<0 else .5
            draw = self.rng.random()
            self.assignment = dict(x=self.x.tolist(),value=value,p=p,draw=draw,action=int(draw<p))
            self.rewards = []
        return self.assignment.copy()

    def start_cycle(self,c,n,spent):
        self.remaining = n
        self.begin = self.used
        self.opened = self.limited = 0
        self.c = c
        self.losses = []
        info = self.assign(c) if self.name=="META" and c<=36 else None
        release = bool(info and info["action"] and c%3)
        rate = min(56,max(40,.9*self.demand)) if self.name=="STEPS" else 48 if release else 56
        if self.name=="META":
            self.energy = 3.5 if release else 4.
        future = max(0,min(LIMIT-self.used-8*n,8*floor(rate*(37-c)/8)))
        self.future = future if self.planning else 0
        self.balance = TARGET-spent-(38-c)*self.energy
        self.plan = dict(assignment=info,rate=rate,demand=self.demand,forecast_j=self.energy,future=self.future,
                         future_j=(37-c)*self.energy if self.planning else 0)

    def visit29(self,k,c,row,allowed,pred,q,ratio,support):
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

    def update(self,intervals,start,end):
        assert self.remaining==0 and len(intervals)==self.opened
        j = (end[0]-start[0])/1000
        sample = min(120,self.used-self.begin+8*self.limited)
        self.plan.update(sample=sample,observed_j=j)
        if self.name=="STEPS":
            self.demand = .75*self.demand+.25*sample
        if self.name=="ENERGY":
            self.energy = .75*self.energy+.25*min(6,max(2,j))
        info = self.plan["assignment"]
        if info:
            u = .25-sum(self.losses)/len(self.losses)-.05*(self.used-self.begin)/60-.05*j/4
            info["utility"] = u
            self.rewards.append(u)
            if self.c%3==0:
                p = info["p"]
                y = sum(self.rewards)/3*(info["action"]-p)/(p*(1-p))
                info["target"] = y
                self.design += np.outer(self.x,self.x)
                self.response += self.x*y
