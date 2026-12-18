"""Componenti FG dalle fasi 19–22, con inizializzazione hardware esplicita."""
import ctypes as ct
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import sys
import time
import torch

root = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/"SPEACE-WSNE-19"))
from esperimento19 import Controller,Trust,Effort,BASE,schedule,controls,evaluation,examples
from esperimento16 import probes
import esperimento10 as lab
from sforzo import flat

profiles = json.loads((root/"SPEACE-WSNE-20"/"risultati.json").read_text())["ALL"]
digest = "f4b531cb4856ea28e54816b6a334fe87389547f8e509fd019c0417a5ac856238"


def init(path):
    global nv,device,cpm
    if path:
        source = Path(path)/"cpm.py"
        assert hashlib.sha256(source.read_bytes()).hexdigest()==digest
        spec = importlib.util.spec_from_file_location("cpm",source)
        cpm = importlib.util.module_from_spec(spec)
        sys.modules["cpm"] = cpm
        sys.dont_write_bytecode = True
        spec.loader.exec_module(cpm)
    else:
        cpm = None
    nv = ct.CDLL("nvml.dll" if sys.platform=="win32" else "libnvidia-ml.so.1")
    checked(nv.nvmlInit_v2())
    device = ct.c_void_p()
    checked(nv.nvmlDeviceGetHandleByIndex_v2(0,ct.byref(device)))
    lab.alignment = alignment


def checked(code):
    if code:
        raise RuntimeError(f"NVML {code}")

def counter():
    v = ct.c_ulonglong()
    checked(nv.nvmlDeviceGetTotalEnergyConsumption(device,ct.byref(v)))
    return v.value


# L'allineamento originale termina con numpy(). La variante locale sposta
# solamente i tre coseni su CPU prima della regolazione E2.
@torch.no_grad()
def alignment(net,probe,banks):
    chunks = [probe.flatten(0,1)]+[b.flatten(0,1) for b in banks]
    data = torch.cat(chunks)
    hidden,heads,p = net.parts(data[:,:7])
    delta = 2*((heads*p).sum(1,keepdim=True)-data[:,7:])*p
    grads = torch.cat([(delta[:,:,None]*hidden).flatten(1),delta],1)
    avg = torch.stack([x.mean(0) for x in grads.split([len(a) for a in chunks])])
    return torch.nn.functional.cosine_similarity(avg[1:],avg[:1],dim=1).cpu().numpy()



def move(bank):
    model = bank.model
    model.net.cuda()
    model.blocks,model.gain = model.blocks.cuda(),model.gain.cuda()
    model.maps = {k:tuple(t.cuda() for t in pair) for k,pair in model.maps.items()}
    for mem in model.memory.values():
        for key in ("ref","probe"):
            mem[key] = mem[key].cuda()
        mem["banks"] = tuple(t.cuda() for t in mem["banks"])
    bank.spare = {k:tuple(t.cuda() for t in head) for k,head in bank.spare.items()}



def propose(role,p):
    now = time.time()
    profile = {key:p[key] for key in ("seconds","joules","quality")}
    node = dict(id="RTX-local",model="FG",local=True,veto=False,timestamp=now,
                wait_s=0,free_mib=torch.cuda.mem_get_info()[0]/2**20,profiles={role:profile})
    job = dict(role=role,private=True,extra_mib=64)
    if cpm is None:
        # Sostituto locale limitato ai profili completi di un singolo nodo senza coda.
        q,t,j = profile["quality"],profile["seconds"],profile["joules"]
        return dict(status="PROPOSAL",mode="adaptive",role=role,provider="single-node",
                    ranking=[dict(quality=q,expected_s=t,estimated_j=j,score=q/(1+t/30+j/3000))])
    reply = cpm.propose(job,[node],{("RTX-local","FG",role)},{},now=now,mode="adaptive")
    assert reply["status"]=="PROPOSAL"
    return reply


class Arbitration(Trust):
    def __init__(self):
        super().__init__()
        self.expert = "CAL"
        self.gaps = []

    def predict(self,h):
        p,fc = super().predict(h)
        fc["raw"] = fc["CAL"]
        fc["CAL"] = fc[self.expert]
        return p,fc

    def close(self,h,p,fc,obs):
        self.observe(h,p,obs)
        if obs is not None:
            def loss(label):
                return sum((v-(j==obs))**2 for j,v in enumerate(fc[label]))/3
            self.gaps = (self.gaps+[loss("raw")-loss("REG")])[-6:]
        self.expert = ("REG" if len(self.gaps)>=2 and sum(self.gaps)>.005*len(self.gaps)
                       else "CAL")


def stamp():
    torch.cuda.synchronize()
    return counter(),time.perf_counter()


def assessment(bank,seed,test):
    _,episodes = probes(seed)
    scores = []
    for k,b,support in episodes:
        j,_ = bank.choose(k,support.to(test[0].device),None,False)
        def error(data):
            y = bank.outputs(k,data)[j]
            return float((y-(1-data[:,7] if b else data[:,7])).square().mean())
        scores.append([k,b,j,error(test[0][k]),error(test[3][k])])
    return scores



def quota(seed,c):
    if c<=4:
        return 1.
    if c<=7:
        return .8
    return (.4,.65,.5)[((c-8)//5+seed-2401)%3]


def allocate(group,share,n,full,ratio,balance):
    cost = n*full/179
    correction = max(-.2,min(.2,balance/(4*cost))) if group in ("HOME","SEL") else 0.
    effective = share+correction
    limit = 6 if effective<ratio-.07 else 1 if effective>ratio+.07 else 2
    return dict(share=share,grant=cost*share,balance=balance,effective=effective,limit=limit)



def stream(seed,flow):
    rng = torch.Generator().manual_seed(seed+5000)
    events = schedule(seed,flow)
    order = [(seed-1+(j if seed<2706 else -j))%5 for j in range(5)]
    absent = {}
    for k in (3,4):
        draw = random.Random(100000+seed*10+k)
        start = 1
        absent[k] = set()
        while start<=37:
            start += draw.randint(4,7)
            absent[k].update(range(start,start+3))
            start += 3
    inverted = set()
    for c in range(1,38):
        if c in events:
            inverted.symmetric_difference_update([events[c]])
        tasks = [k for k in order if c not in absent.get(k,())]
        for k in tasks:
            data = examples(torch.rand(512,2,generator=rng),k)
            if k in inverted:
                data[:,7] = 1-data[:,7]
            yield c,k,data,torch.randint(512,(24,128),generator=rng),tasks


class Hazard:
    def __init__(self):
        self.age = {3:0,4:0}
        self.counts = {}

    def observe(self,tasks):
        for k in (3,4):
            age = self.age[k]
            if age:
                pair = self.counts.setdefault(age,[0,0])
                pair[0] += int(k not in tasks)
                pair[1] += 1
            self.age[k] = age+1 if k in tasks else 0

    def predict(self,k):
        hit,total = self.counts.get(self.age[k],(0,0))
        return (1+hit)/(5+total)


class Preventive(Effort):
    def __init__(self,*args):
        super().__init__(*args)
        self.anchors = {}

    def drift(self,k):
        if k not in self.maps:
            return None
        imp,w = self.maps[k]
        return float((imp*(flat(self.net.parameters())-w).square()).sum()/imp.sum())


def prevention(g,k,model,row,hazard,pred,budget,ratio):
    model.anchors.pop(k,None)
    row["extra"] = sorted(model.anchors)
    if k<3:
        return False
    age = hazard.age[k]
    prob = hazard.predict(k)
    row.update(age=age,hazard=prob)
    if g!="STEP" or age<2:
        return False
    drift = model.drift(k)
    frag = .5*min(1,min(row["scores"])/.04)+.5*(.5 if drift is None else min(1,drift/.001))
    score = .4*frag+.4*prob+.2*max(pred)
    threshold = .40+.35*(ratio-budget["effective"])
    row.update(drift=drift,priority=score,cutoff=threshold)
    return score>=threshold
