"""Riserva calcolata prima delle osservazioni del ciclo corrente."""
from math import floor
from selezione import Selective

LIMIT = 2240
TARGET = 159.246638


class Regulation(Selective):
    def __init__(self,group,branch_j,visit_j):
        self.adaptive = group=="PRED-HOME"
        self.planning = self.adaptive or group=="RESERVE"
        self.capped = self.planning or group=="CAP"
        self.cost = self.base = branch_j
        self.unit = visit_j
        self.used = 0
        self.demand,self.energy = 60.,4.
        super().__init__("VOI" if self.capped else group,branch_j/visit_j)

    def start_cycle(self,c,n,spent):
        self.remaining = n
        self.begin = self.used
        self.opened = self.limited = 0
        rate = min(56,max(40,.9*self.demand)) if self.adaptive else 56
        future = max(0,min(LIMIT-self.used-8*n,8*floor(rate*(37-c)/8)))
        self.future = future if self.planning else 0
        self.balance = TARGET-spent-(38-c)*self.energy
        self.plan = dict(demand=self.demand,forecast_j=self.energy,future=self.future,
                         future_j=(37-c)*self.energy if self.planning else 0)

    def visit28(self,k,c,row,allowed,pred,q,ratio,support):
        left = LIMIT-self.used if self.capped else 48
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
        assert not self.capped or self.used<=LIMIT

    def update(self,intervals,start,end):
        assert self.remaining==0 and len(intervals)==self.opened
        j = (end[0]-start[0])/1000
        sample = min(120,self.used-self.begin+8*self.limited)
        self.plan.update(sample=sample,observed_j=j)
        if self.adaptive:
            self.demand = .75*self.demand+.25*sample
            self.energy = .75*self.energy+.25*min(6,max(2,j))
            if intervals:
                cost = j/(end[1]-start[1])*sum(intervals)/len(intervals)
                self.cost = .75*self.cost+.25*min(4*self.base,max(.1*self.base,cost))
