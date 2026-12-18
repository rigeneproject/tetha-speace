"""Apprendimento con esiti differiti. Nessun accesso agli errori di test."""
import numpy as np


class Delayed:
    def __init__(self,group):
        self.group = group
        self.pending = {}
        self.history = {3:[],4:[]}
        self.A = np.stack([np.eye(6),np.eye(6)])
        self.b = np.zeros((2,6))

    def visit(self,k,c,row,allowed,pred,q,ratio):
        if k<3 or self.group not in ("DELAY","HIST","META"):
            return False
        err = min(1.,min(row["scores"])/.05)
        h = self.history[k]
        if k in self.pending:
            start,action,features = self.pending[k]
            if c-start<3:
                return False
            del self.pending[k]
            reward = features[2]-err
            row["feedback"] = [start,action,reward]
            h.append((action,reward))
            self.A[action] += np.outer(features,features)
            self.b[action] += features*reward
        if not allowed or row["age"]<2:
            return False
        x = np.array([1.,k-3,err,row["hazard"],max(pred),q])
        if self.group=="DELAY":
            action = 1 if not h else h[-1][0] if h[-1][1]>0 else 1-h[-1][0]
        elif self.group=="HIST":
            means = []
            for j in range(2):
                v = [r for a,r in h if a==j]
                means.append(sum(v)/(1+len(v)))
            action = 1-len(h) if len(h)<2 else int(means[1]>means[0])
        else:
            scores = []
            for j in range(2):
                z = np.linalg.solve(self.A[j],x)
                scores.append(float(z@self.b[j]+.15*np.sqrt(x@z)-j*.05*max(0.,ratio-q)))
            action = int(scores[1]>scores[0])
            row["ucb"] = scores
        self.pending[k] = (c,action,x)
        row["decision"] = [action,x.tolist()]
        return bool(action)
