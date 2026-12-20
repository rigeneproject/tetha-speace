"""Misura su un unico dispositivo CUDA con contatore NVML."""
import sys, json, time, runpy, hashlib, gzip, os
from pathlib import Path
import torch
from torch import nn
import torch.nn.functional as F
import numpy as np
from dati import dataset, GROUPS, SEEDS, order, OPEN, select, design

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
def infer(net,x,g):
    return torch.cat([net(torch.from_numpy(batch).cuda(),g).cpu()
                      for batch in np.array_split(x,range(128,len(x),128))]).numpy()


def calibrate(net,x,y):
    start = hw.stamp()
    p,q = infer(net,x,0),infer(net,x,3)
    X = np.vstack([design(x,p,c) for c in OPEN])
    diff = (p.astype(float)-y)**2-(q.astype(float)-y)**2
    target = np.concatenate([diff[:,c-1:].mean(1) for c in OPEN])
    w = np.linalg.solve(X.T@X+np.eye(X.shape[1]),X.T@target)
    end = hw.stamp()
    return w,dict(start=start,end=end,peak=torch.cuda.max_memory_allocated(),
                  weights=w.tolist(),early=p[:,15:].tolist(),picard=q[:,15:].tolist(),
                  prefix=p[:,:15].tolist())


def route(net,x,g,w):
    if g==1:
        return infer(net,x,3),np.ones(len(x),int),8,None
    p = infer(net,x,0)
    if g==0:
        return p,np.zeros(len(x),int),0,None
    first,scores = select(x,p,g,w)
    calls = 0
    for c in OPEN:
        ids = np.flatnonzero(first==c)
        if len(ids):
            calls += (len(ids)+127)//128
            p[ids,c-1:] = infer(net,x[ids],3)[:,c-1:]
    return p,first,calls,scores


def evaluate(net,x,g,w,warm):
    reps = 1 if warm else 256 if g==0 else 8
    torch.cuda.reset_peak_memory_stats()
    start = hw.stamp()
    for i in range(reps):
        pred,first,calls,scores = route(net,x,g,w)
        if i==0:
            baseline = pred
        else:
            assert np.array_equal(baseline,pred)
    end = hw.stamp()
    peak = torch.cuda.max_memory_allocated()
    drift = 0.
    for c in (19,25,31):
        prefix,when,_,_ = route(net,x[:,:c],g,w)
        assert np.array_equal(when,np.where(first<=c,first,0))
        drift = max(drift,float(abs(prefix-pred[:,:c]).max()))
    assert drift<1e-4 and np.isfinite(pred).all()
    return dict(start=start,end=end,peak=peak,drift=drift,p=pred[:,15:].tolist(),
                reps=reps,first=first.tolist(),calls=calls,
                scores=None if scores is None else scores.tolist())


def run(seed,warm=False):
    x,y,*_ = dataset(seed,True)
    trainset = list(zip(torch.from_numpy(x).split(128),torch.from_numpy(y).float().split(128)))
    test = dataset(seed)[0]
    cx,cy = dataset(seed,2)[:2]
    before = None if warm else idle()
    torch.cuda.reset_peak_memory_stats()
    start = hw.stamp()
    net,loss = train(seed,trainset[:2] if warm else trainset)
    training = dict(start=start,end=hw.stamp(),loss=loss,peak=torch.cuda.max_memory_allocated())
    torch.cuda.reset_peak_memory_stats()
    w,cal = calibrate(net,cx,cy)
    results = {}
    for name in order(seed):
        row = results[name] = evaluate(net,test,GROUPS.index(name),w,warm)
        print(seed,name,row["calls"],round((row["end"][0]-row["start"][0])/1000/row["reps"],3),flush=True)
    return dict(seed=seed,train=training,cal=cal,results=results,idle=[before,None if warm else idle()])


if __name__=="__main__":
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Sorgente ParaTTT diversa dalla revisione fissata")
    ops = runpy.run_path(str(path))
    torch.set_num_threads(1)
    assert torch.cuda.device_count()==1
    hw.init(sys.argv[2])
    try:
        run(3899,True)
        print("Warm-up completato",flush=True)
        meta = dict(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda,
                    numpy=np.__version__,cpm=hw.digest,reference=SHA,protocol="9c8237dc4fb490f9b19592ddc537d71d2afa3f54")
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
