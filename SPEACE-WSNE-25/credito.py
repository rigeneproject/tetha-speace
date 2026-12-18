"""Effetto controllato di un singolo intervento su esempi successivi."""
from copy import deepcopy
import numpy as np
import torch
from politica import Delayed


class Credit(Delayed):
    def __init__(self,group,prior):
        super().__init__(group)
        self.active = group in ("CF","PERSIST")
        assert prior is None or group=="PERSIST"
        self.M,self.v,self.n = np.eye(6),np.zeros(6),0
        if prior:
            self.M,self.v,self.n = np.array(prior["M"]),np.array(prior["v"]),prior["n"]

    def state(self):
        return dict(M=self.M.tolist(),v=self.v.tolist(),n=self.n)

    @torch.no_grad()
    def visit25(self,k,c,row,allowed,pred,q,ratio,support):
        if not self.active:
            return self.visit(k,c,row,allowed,pred,q,ratio)
        if k<3:
            return False
        err = min(1.,min(row["scores"])/.05)
        if k in self.pending:
            start,action,x,arms = self.pending[k]
            if c-start<3:
                return False
            del self.pending[k]
            losses = [float((net(support[:,:7]).flatten()-support[:,7]).square().mean()) for net in arms]
            effect = min(1.,losses[0]/.05)-min(1.,losses[1]/.05)
            row["effect"] = [start,action,losses,effect,float(x[2]-err)]
            self.M += np.outer(x,x)
            self.v += x*effect
            self.n += 1
        if not allowed or row["age"]<2:
            return False
        x = np.array([1.,k-3,err,row["hazard"],max(pred),q])
        score = float(x@np.linalg.solve(self.M,self.v))
        price = .05*max(0.,ratio-q)
        action = int(score>price)
        row["decision"] = [action,x.tolist()]
        row["estimate"] = [self.n,score,price]
        return bool(action)

    def fork(self,k,c,row,model,batch,idx,check):
        action,features = row["decision"]
        alt = deepcopy(model)
        assert all(torch.equal(p,q) and p.data_ptr()!=q.data_ptr()
                   for p,q in zip(model.net.parameters(),alt.net.parameters()))
        result = alt.train_budget(k,batch,idx,"AUTO" if action else "FULL",
                                  check if action else None,min(row["scores"]))
        result["eligible"] = bool(action)
        row["alternative"] = result
        return alt.net

    def freeze(self,k,c,row,model,other):
        action,x = row["decision"]
        nets = [deepcopy(model.net),other]
        if action:
            nets.reverse()
        if row["steps"]==row["alternative"]["steps"]:
            assert all(torch.equal(p,q) for p,q in zip(*(net.parameters() for net in nets)))
        self.pending[k] = (c,action,np.array(x),nets)
