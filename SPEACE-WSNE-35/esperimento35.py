"""Misura su un unico dispositivo CUDA con contatore NVML."""
import sys, json, time, runpy, hashlib, gzip, os
from pathlib import Path
import torch
from torch import nn
import torch.nn.functional as F
import numpy as np
from dati import dataset, GROUPS, SEEDS, order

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
def evaluate(net,batches,g,reps):
    torch.cuda.reset_peak_memory_stats()
    start = hw.stamp()
    for i in range(reps):
        pred = torch.cat([net(x.cuda(),g)[:,15:].cpu() for x in batches])
        if i==0:
            first = pred
        else:
            assert torch.equal(first,pred)
    end = hw.stamp()
    peak = torch.cuda.max_memory_allocated()
    prefix = net(batches[0][:,:24].cuda(),g).cpu()[:,15:]
    drift = float((prefix-first[:128,:9]).abs().max())
    assert drift<1e-4 and torch.isfinite(first).all()
    return dict(start=start,end=end,peak=peak,drift=drift,p=first.tolist())


def run(seed,warm=False):
    x,y,*_ = dataset(seed,True)
    trainset = list(zip(torch.from_numpy(x).split(128),torch.from_numpy(y).float().split(128)))
    test = torch.from_numpy(dataset(seed)[0]).split(128)
    before = None if warm else idle()
    torch.cuda.reset_peak_memory_stats()
    start = hw.stamp()
    net,loss = train(seed,trainset[:2] if warm else trainset)
    training = dict(start=start,end=hw.stamp(),loss=loss,peak=torch.cuda.max_memory_allocated())
    results = {}
    for name in order(seed):
        results[name] = evaluate(net,test,GROUPS.index(name),1 if warm else 8)
        if not warm:
            print(seed,name,round((results[name]["end"][0]-results[name]["start"][0])/8000,3),flush=True)
    return dict(seed=seed,train=training,results=results,idle=[before,None if warm else idle()])


if __name__=="__main__":
    path = Path(sys.argv[1])
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SHA:
        raise ValueError("Sorgente ParaTTT diversa dalla revisione fissata")
    ops = runpy.run_path(str(path))
    torch.set_num_threads(1)
    assert torch.cuda.device_count()==1
    hw.init(sys.argv[2])
    try:
        run(3799,True)
        print("Warm-up completato",flush=True)
        meta = dict(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda,
                    numpy=np.__version__,cpm=hw.digest,reference=SHA,protocol="d1c92a6e256df0d15cab16a101cde7c9cb195677")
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
