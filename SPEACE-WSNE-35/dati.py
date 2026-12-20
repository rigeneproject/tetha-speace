import numpy as np
import random

GROUPS = ["EARLY-RETURN-META","PARATTT-FROZEN","PARATTT-EXACT","PARATTT-PICARD-2","PARATTT-PICARD-4"]
SEEDS = range(3801,3811)
NOISE = [0,.05,.15,.25]


def order(seed):
    return random.Random(202635+seed).sample(GROUPS,5)


def dataset(seed,train=False):
    rng = np.random.default_rng([seed,int(train),35])
    n = 4096 if train else 1024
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
