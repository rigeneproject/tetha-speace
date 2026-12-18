"""Decisione di acquistare una singola osservazione del beneficio locale."""
from math import erfc,exp,pi,sqrt
import numpy as np
from credito import Credit


def filters(h,margin,q,relative_cost):
    uncertainty = .03*sqrt(h)
    s = .03*h/sqrt(1+h)
    z = abs(margin)/s
    value = s*(exp(-.5*z*z)/sqrt(2*pi)-.5*z*erfc(z/sqrt(2)))
    cost = .005*relative_cost/max(.20,q)
    return dict(h=h,uncertainty=uncertainty,value=value,cost=cost,
                UNC=uncertainty>=.03,VOI=value>cost,CF=True)


class Selective(Credit):
    def __init__(self,group,relative_cost):
        super().__init__(group,None)
        self.active = group in ("CF","UNC","VOI")
        self.relative_cost = relative_cost
        self.skipped = {}

    def visit26(self,k,c,row,allowed,pred,q,ratio,support):
        if k in self.skipped:
            if c-self.skipped[k]<3:
                return False
            row["expired"] = self.skipped.pop(k)
        action = self.visit25(k,c,row,allowed,pred,q,ratio,support)
        if self.active and "decision" in row:
            _,score,price = row["estimate"]
            x = np.array(row["decision"][1])
            h = float(x@np.linalg.solve(self.M,x))
            gate = filters(h,score-price,q,self.relative_cost)
            row["gate"] = gate
            if not gate[self.group]:
                self.skipped[k] = c
        return action
