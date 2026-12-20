"""Misura su un unico dispositivo CUDA con contatore NVML."""
import sys, json, time, runpy, hashlib, gzip, os
from pathlib import Path
import torch
from torch import nn
import torch.nn.functional as F
import numpy as np
from dati import dataset, GROUPS, SEEDS, order, SIZES, update, checks, candidates, sparse, risks, tune

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"SPEACE-WSNE-24"))
import runtime24 as hw

SHA = "340eff67a9f33a470d306904c729af12fa3235ad8e6fe2353ea60a2c1500285e"


def features(x):
    d = (x[:,1:2]-x[:,:1])%3
    move = ((x[:,1:]-x[:,:-1])*d)%3
    move = F.pad(move,(1,0))
    return torch.stack([move==i for i in range(3)],-1).float()


class Memory(nn.Module):
    def __init__(self):
        super().__init__()
        self.proj = nn.Linear(3,48)
        self.w1 = nn.Parameter(torch.randn(1,16,16)/4)
        self.w2 = nn.Parameter(torch.randn(1,16,16)/4)
        self.out = nn.Linear(16,1)

    def forward(self,x,g):
        z = features(x)
        if g==0:
            l = z[:,:,1]*.85+.05
            a = l[:,1:]*l[:,:-1]
            return F.pad(a/(a+1/9),(1,0))
        q,k,v = self.proj(z).unsqueeze(2).chunk(3,-1)
        u = torch.ones_like(q[...,0])
        args = (F.normalize(q,dim=-1),F.normalize(k,dim=-1),v,-.15*u,.6*u,.35*u,self.w1)
        if g<=2:
            h,_ = ops["naive_recurrent_parattt"](*args,W2=self.w2,update_hidden=g==2)
        else:
            h,_ = ops["naive_picard_parattt"](*args,W2=self.w2,num_iters=2*(g-2),damping=.8)
        return self.out(h.squeeze(2)*4).squeeze(-1).sigmoid()


def train(seed,inputs):
    torch.manual_seed(seed)
    net = Memory().cuda()
    opt = torch.optim.Adam(net.parameters(),lr=.025)
    losses = []
    for x,y in inputs:
        opt.zero_grad(set_to_none=True)
        p = net(x.cuda(),2)
        loss = F.binary_cross_entropy(p[:,15:],y.cuda()[:,15:])
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        losses.append(loss.item())
    return net.eval(),losses


def idle():
    a = hw.stamp()
    time.sleep(5.05)
    return [a,hw.stamp()]


@torch.no_grad()
def infer(net,x,g,size=128):
    return torch.cat([net(torch.from_numpy(batch).cuda(),g).cpu()
                      for batch in np.array_split(x,range(size,len(x),size))]).numpy()


def risk_fit(net,x,y):
    torch.cuda.reset_peak_memory_stats()
    start = hw.stamp()
    p = infer(net,x,0)
    X,target = candidates(x,p,y)
    w = np.linalg.solve(X.T@X+np.eye(X.shape[1]),X.T@target)
    end = hw.stamp()
    return w,dict(start=start,end=end,peak=torch.cuda.max_memory_allocated(),
                  weights=w.tolist(),count=len(target)),p


def route(net,x,v,pair,size):
    p = infer(net,x,0)
    if pair is None:
        first,mask = checks(x,p,v)
    else:
        first,mask,local = sparse(p[:,15:],risks(x,p,v),pair)
        p[:,15:] = local
    ids = np.flatnonzero(first)
    if len(ids):
        q = infer(net,x[ids],3,size)[:,15:]
        e = p[ids,15:]
        p[ids,15:] = np.where(mask[ids],np.minimum(e,q),e)
    return p[:,15:],mask,(len(ids)+127)//128


def stop(start):
    return dict(start=start,end=hw.stamp(),peak=torch.cuda.max_memory_allocated())


def begin():
    torch.cuda.reset_peak_memory_stats()
    return hw.stamp()


def run(seed,warm=False):
    x,y = dataset(seed,True)[:2]
    inputs = list(zip(torch.from_numpy(x).split(128),torch.from_numpy(y).float().split(128)))
    tests = [dataset(seed,i+3)[0] for i in range(6)]
    cx,cy = dataset(seed,2)[:2]
    before = None if warm else idle()
    start = begin()
    net,loss = train(seed,inputs[:2] if warm else inputs)
    training = dict(**stop(start),loss=loss)
    v,risk,cp = risk_fit(net,cx,cy)
    memory = [None]*5
    episodes = []
    for i,size in enumerate(SIZES[:1] if warm else SIZES):
        test = tests[i]
        start = begin()
        for _ in range(8):
            cq = infer(net,cx,3,size)[:,15:]
        profile = stop(start)
        unit = (profile["end"][0]-start[0])/64000
        assert unit>0
        if not i:
            saved = cq
        else:
            assert np.max(abs(saved-cq))<1e-4
        results = {}
        for name in order(seed,i):
            g = GROUPS.index(name)
            request = bool(g and memory[g] is None)
            price = unit if request else memory[g]
            pair = selection = None
            if g:
                start = begin()
                pair,_ = tune(cx,cp,saved,cy,v,price)
                selection = stop(start)
            start = begin()
            for rep in range(4):
                p,mask,calls = route(net,test,v,pair,size)
                if rep==0:
                    base = p
                else:
                    assert np.array_equal(p,base)
            ev = stop(start)
            joules = (ev["end"][0]-start[0])/4000
            memory[g] = update(g,price,joules,calls)
            results[name] = dict(ev=ev,selection=selection,request=request,price=price,
                                 pair=pair,calls=calls,state=memory[g],p=p.tolist(),mask=mask.tolist())
        episodes.append(dict(size=size,profile=profile,results=results))
        print(seed,i+1,size,round(unit,3),results[GROUPS[4]]["request"],flush=True)
    after = None if warm else idle()
    for test,ep in zip(tests,episodes):
        ep["ref"] = [infer(net,test,0).tolist(),infer(net,test,3,ep["size"])[:,15:].tolist()]
    return dict(seed=seed,train=training,risk=risk,cal=[cp.tolist(),saved.tolist()],
                episodes=episodes,idle=[before,after])


if __name__=="__main__":
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Sorgente ParaTTT diversa dalla revisione fissata")
    ops = runpy.run_path(str(path))
    torch.set_num_threads(1)
    assert torch.cuda.device_count()==1
    hw.init(sys.argv[2])
    try:
        run(4199,True)
        print("Warm-up completato",flush=True)
        meta = dict(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda,
                    numpy=np.__version__,cpm=hw.digest,reference=SHA,protocol="e9c04d1d72282eeba80bb58bc89085cbaa35984b")
        out = Path("blocchi")
        out.mkdir(exist_ok=True)
        for seed in SEEDS:
            dest = out/f"{seed}.json.gz"
            if dest.exists():
                with gzip.open(dest,"rt") as f:
                    assert json.load(f)["hardware"]==meta
                continue
            block = run(seed)
            tmp = dest.with_suffix(".tmp")
            with gzip.open(tmp,"wt") as f:
                json.dump(dict(hardware=meta,**block),f,allow_nan=False,separators=(",",":"))
            os.replace(tmp,dest)
    finally:
        hw.checked(hw.nv.nvmlShutdown())
