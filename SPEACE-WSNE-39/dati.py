import numpy as np
import random

GROUPS = ["META-CONFIRM","ENERGY-AWARE-META","ENERGY-CACHED","ENERGY-INCREMENTAL","ENERGY-HOMEOSTATIC"]
SIZES = (128,128,64,64,128,128)
SEEDS = range(4201,4211)
NOISE = [0,.05,.15,.25]


def order(seed,i):
    return random.Random(202639+10*seed+i).sample(GROUPS,5)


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


def risks(x,p,v):
    r = np.zeros_like(p[:,15:],dtype=float)
    for j in range(r.shape[1]):
        ids = np.flatnonzero(p[:,15+j]>=.8)
        if len(ids):
            r[ids,j] = np.clip(design(x[ids],p[ids],j+16)@v,0,1)
    return r


def sparse(e,r,pair):
    a,b = pair
    mask = (e>=.8)&(r>a)&(r<b)
    local = np.where((e>=.8)&(r>=b),1-r,e).astype(np.float32)
    first = np.where(mask.any(1),mask.argmax(1)+16,0)
    return first,mask,local


def tune(x,p,q,y,v,unit):
    r = risks(x,p,v)
    e,t = p[:,15:],y[:,15:]
    pos = t.any(1)
    grid = []
    for a in (.05,.10,.15,.20,.25):
        for b in (.55,.65,.75,.85,.95):
            first,mask,local = sparse(e,r,(a,b))
            calls = (int(sum(first>0))+127)//128
            pred = np.where(mask,np.minimum(e,q),local).astype(float)
            alarm = pred>=.8
            false = float(alarm[~pos].any(1).mean())
            miss = float((~(alarm[pos]&t[pos]).any(1)).mean())
            brier = float(((pred-t)**2).mean())
            grid.append(dict(a=a,b=b,calls=calls,false=false,miss=miss,brier=brier,
                             score=false+miss+brier+.02*unit*calls))
    best = min(grid,key=lambda z:(z["score"],z["calls"],z["a"],z["b"]))
    return (best["a"],best["b"]),grid


def update(g,price,joules,calls):
    # None richiede la profilazione al prossimo episodio.
    if g in (0,1):
        return None
    if not calls:
        return price
    observed = joules/calls
    if g==3:
        return .5*(price+observed)
    if g==4 and abs(observed/price-1)>.35:
        return None
    return price
