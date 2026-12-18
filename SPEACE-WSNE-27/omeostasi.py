"""Tetto condiviso e aggiornamento causale del prezzo prima della visita."""
from selezione import Selective,filters
import numpy as np

LIMIT = 2240


class Regulation(Selective):
    def __init__(self,group,branch_j,visit_j):
        self.home = group=="HOME-VOI"
        self.capped = self.home or group=="CAP"
        self.name = group
        self.cost = self.base = branch_j
        self.unit = visit_j
        self.used = self.wallet = 0
        super().__init__("VOI" if self.capped else group,branch_j/visit_j)

    def visit27(self,k,c,row,allowed,pred,q,ratio,support):
        row.update(used_before=self.used,wallet_before=self.wallet,cost_j=self.cost)
        factor = 1+min(1,max(0,(self.used-LIMIT*(c-1)/37)/224)) if self.home else 1.
        self.relative_cost = factor*self.cost/self.unit
        action = self.visit26(k,c,row,allowed,pred,q,ratio,support)
        if "gate" in row:
            gate = row["gate"]
            gate["pressure"] = factor
            gate["open"] = gate[self.group] and (not self.capped or LIMIT-self.used>=48)
            if not gate["open"]:
                self.skipped[k] = c
                if self.home:
                    self.wallet = min(32,self.wallet+8)
        return action

    def limits(self,row,k,balance):
        left = LIMIT-self.used if self.capped else 48
        divert = bool(self.home and self.wallet and row["eligible"] and "gate" not in row
                      and (k>=3 or min(row["scores"])>=.004) and balance>=0 and left>=48)
        return min(24,left),divert

    def charge(self,row):
        self.used += row["steps"]+row.get("alternative",{}).get("steps",0)
        self.wallet -= row["reassigned"]
        assert 0<=self.wallet<=32 and (not self.capped or self.used<=LIMIT)

    def update(self,intervals,start,end):
        if self.home and intervals:
            watts = (end[0]-start[0])/1000/(end[1]-start[1])
            sample = watts*sum(intervals)/len(intervals)
            self.cost = .75*self.cost+.25*min(4*self.base,max(.1*self.base,sample))
