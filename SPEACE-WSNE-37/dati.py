import numpy as np
import random

GROUPS = ["EARLY","PARATTT-PICARD-2","HYBRID-META","HYBRID-CONFIRM","HYBRID-META-CONFIRM"]
OPEN = (19,25,31)
SEEDS = range(4001,4011)
NOISE = [0,.05,.15,.25]


def order(seed):
    return random.Random(202637+seed).sample(GROUPS,5)


def dataset(seed,train=False):
    rng = np.random.default_rng([seed,int(train),35])
    n = 4096 if train==1 else 1024
    t = np.arange(37)
    def draw(lo,hi):
        return rng.integers(lo,hi,(n,1))
    kind = rng.permutation(np.repeat([0,1,2],[n//2,n//4,n//4]))[:,None]
    onset = 12+draw(6,15)
    noise = draw(0,4)
    d = 2*draw(0,2)-1
    a = (draw(0,3)+d*t)%3
    last = (draw(0,3)+np.where(kind==0,d,-d)*t)%3
    last = np.where(kind==2,rng.integers(0,3,(n,37)),last)
    clean = np.where(t<12,a,np.where(t<onset,draw(0,3),last))
    flip = (rng.random((n,37))<np.array(NOISE)[noise]) & (t>=5)
    x = (clean+flip*rng.integers(1,3,(n,37)))%3
    y = (t>=onset)&(kind==0)
    return x,y,kind.ravel(),onset.ravel(),noise.ravel()


def design(x,p,c):
    # p parte dal ciclo 1. Non accedere a osservazioni successive.
    z = (np.diff(x[:,:c],axis=1)*((x[:,1]-x[:,0])%3)[:,None])%3
    a = [p[:,c-1],np.full(len(x),c/37)]
    for n in (6,c-1):
        a.extend([(z[:,-n:]==j).mean(1) for j in range(3)])
        a.append((p[:,c-n:c]>=.8).mean(1))
    u = np.column_stack(a)
    i,j = np.triu_indices(u.shape[1])
    return np.column_stack((np.ones(len(x)),u,u[:,i]*u[:,j]))


def select(x,p,w):
    first = np.zeros(len(x),dtype=int)
    scores = []
    for c in OPEN:
        if c>x.shape[1]:
            break
        value = design(x,p,c)@w
        accept = value>.025
        scores.append(value)
        first[(first==0)&accept] = c
    return first,np.stack(scores,1)


def candidates(x,p,y):
    i,j = np.where(p[:,15:]>=.8)
    X = np.empty((len(i),66))
    for k in np.unique(j):
        ids = i[j==k]
        X[j==k] = design(x[ids],p[ids],int(k)+16)
    return X,(~y[i,j+15]).astype(float)


def checks(x,p,w):
    mask = p[:,15:]>=.8
    if w is not None:
        active = np.zeros(len(x),bool)
        for j in range(mask.shape[1]):
            ids = np.flatnonzero(mask[:,j])
            if not len(ids):
                continue
            r = np.clip(design(x[ids],p[ids],j+16)@w,0,1)
            mask[ids,j] = r+.25*r*(1-r)>np.where(active[ids],.02,.15)
            active |= mask[:,j]
    first = np.where(mask.any(1),mask.argmax(1)+16,0)
    return first,mask
