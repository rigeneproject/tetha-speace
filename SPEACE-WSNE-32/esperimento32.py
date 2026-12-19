"""WSNE-32. Confronto delle politiche con riserva futura."""
from copy import deepcopy
import ctypes as ct
import json
import random
import sys
import time
from pathlib import Path
import torch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"SPEACE-WSNE-24"))
import runtime24 as hw
from runtime24 import (Controller,Arbitration,BASE,schedule,controls,evaluation,propose,
                       assessment,profiles,allocate,quota,stream,Preventive,Hazard,prevention)
old = Path(__file__).resolve().parents[1]/"SPEACE-WSNE-25"
sys.path.insert(0,str(old))
sys.path.insert(0,str(old.parent/"SPEACE-WSNE-26"))
from piano import Regulation
reference = json.loads((old/"risultati.json").read_bytes())["ALL"]

GROUPS = ["RANDOM","TRANSFER-META","LOCAL-META","COUNTERFACTUAL-META","REVERSIBLE-META"]


def power_mw():
    mw = ct.c_uint()
    hw.checked(hw.nv.nvmlDeviceGetPowerUsage(hw.device,ct.byref(mw)))
    return mw.value


def prepare(policy,n,model):
    a = policy.plan["assignment"]
    if policy.name not in ("COUNTERFACTUAL-META","REVERSIBLE-META") or not a or policy.c%3!=1:
        return None
    delta = policy.probability(a["full"])-policy.probability(a["local"])
    if not delta:
        return None
    def steps(rate):
        left = 2240-policy.begin
        left -= max(0,min(left-8*n,rate*(37-policy.c)))
        result = []
        for i in range(n):
            size = max(0,min(24,left-8*(n-i-1)))
            result.append(size)
            left -= size
        return result
    arms = [steps(56),steps(48)]
    if arms[0]==arms[1]:
        return None
    t = hw.stamp()
    copies = [deepcopy(model),deepcopy(model)]
    for p,q,r in zip(*(m.net.parameters() for m in [model,*copies])):
        assert len({p.data_ptr(),q.data_ptr(),r.data_ptr()})==3 and torch.equal(p,q) and torch.equal(p,r)
    return copies,dict(delta=delta,arms=arms,start=t,ready=hw.stamp())


def validate(pair,visits,seed,inverted,policy):
    copies,record = pair
    record["resume"] = hw.stamp()
    rng = torch.Generator().manual_seed(4100000+100*seed+policy.c)
    data = [controls(rng,k,k in inverted).reshape(-1,8).cuda() for k,_,_ in visits]
    losses = []
    for model,steps in zip(copies,record["arms"]):
        for (k,batch,idx),limit in zip(visits,steps):
            result = model.train_budget(k,batch,idx,"FULL",None,0.,max_steps=limit)
            assert result["steps"]==limit
        with torch.no_grad():
            losses.append([float((model.net(x[:,:7]).flatten()-x[:,7]).square().mean()) for x in data])
    gain = record["delta"]*(sum(losses[0])-sum(losses[1]))/len(data)
    policy.observe_gain(gain)
    record.update(losses=losses,gain=gain,stop=hw.stamp())
    policy.plan["probe"] = record


def run(seed,flow,g,short=False):
    device = "cuda"
    stamp = hw.stamp
    torch.cuda.reset_peak_memory_stats()
    initial = stamp()
    trial = 51+(seed-3501)%3
    genome = json.loads((BASE/"politiche.json").read_text())[str(trial)]["genome"]
    model = Preventive(seed,genome,"FG")
    bank = Controller(model,"CAL24")
    bank.trust = trust = Arbitration()
    hw.move(bank)
    test = [x.to(device) for x in evaluation(seed)]
    rng = torch.Generator().manual_seed(920000+seed)
    events = schedule(seed,flow)
    inverted = set()
    rows,cycles = [],[]
    profiles_cpm = {
        m:propose("quota-"+m,profiles[m]["mean"]) for m in ("REG24","META")}
    full,low = [profiles_cpm[m]["ranking"][0]["estimated_j"] for m in ("REG24","META")]
    total = 0.
    previous_visit = [0]*5
    pauses = [0]*5
    hazard = Hazard()
    for name in ("CF","META"):
        profiles_cpm["old_"+name] = propose("WSNE25-"+name,reference[name]["mean"])
    a,b = [profiles_cpm["old_"+m]["ranking"][0]["estimated_j"] for m in ("CF","META")]
    branch_j = max(0.,a-b)/reference["CF"]["mean"]["choices"]
    policy = Regulation(g,branch_j,full/179,seed,flow)
    opening = policy.state()
    for c,k,batch,idx,tasks in stream(seed,flow):
        if not rows or rows[-1]["c"]!=c:
            intervals = []
            spent = (cycles[-1]["end"][0]-initial[0])/1000 if cycles else 0.
            policy.start_cycle(c,len(tasks),spent)
            hazard.observe(tasks)
            for missing in {3,4}-set(tasks):
                model.memory.pop(missing,None)
            budget = allocate("SEL",quota(seed-1100,c),len(tasks),full,low/full,total-spent)
            total += budget["grant"]
            h = bank.history[:]
            p,fc = trust.predict(h)
            expert = trust.expert
            pred = fc["CAL"]
            if c in events:
                inverted.symmetric_difference_update([events[c]])
            pair = prepare(policy,len(tasks),model)
            visits = []
        batch = batch.to(device)
        if pair:
            visits.append((k,batch,idx))
        known = k in bank.seen
        row = bank.start(k,batch[:16])
        before = bank.read(k,test[0][k])
        recover = known and (row["signal"]>.08 or row["changed"] and not row["created"])
        probability = pred[k] if k<3 else 0.
        gap = known and c-previous_visit[k]>1
        risk = known and (gap or (min(row["scores"])>.02 and probability<.5))
        extend = known and not recover and row["mature"]>=2 and pauses[k]<budget["limit"]
        step = prevention(g,k,model,row,hazard,pred,budget,low/full)
        reserve = policy.visit32(k,c,row,extend and not risk,pred,budget["effective"],low/full,batch[:16])
        reserved = risk or step or reserve
        eligible = (recover or extend) and not reserved
        row.update(risk=risk,candidate=step,gap=gap,reserved=reserved,eligible=eligible)
        previous_visit[k] = c
        check = controls(rng,k,k in inverted)
        maximum,redirect = min(24,row["available"]),False
        row.update(maximum=maximum,redirect=redirect,reassigned=0)
        fork = "gate" in row and row["gate"]["open"]
        if fork:
            torch.cuda.synchronize()
            t0 = time.perf_counter()
            other = policy.fork(k,c,row,model,batch,idx,check.to(device))
            torch.cuda.synchronize()
            t1 = time.perf_counter()
        row.update(model.train_budget(k,batch,idx,"AUTO" if eligible else "FULL",
                                      check.to(device) if eligible else None,min(row["scores"]),
                                      max_steps=maximum,redirect=redirect))
        if fork:
            torch.cuda.synchronize()
            t2 = time.perf_counter()
            policy.freeze(k,c,row,model,other)
            del other
            torch.cuda.synchronize()
            t3 = time.perf_counter()
            row["timing"] = [t0,t1,t2,t3]
            intervals.append((t1-t0)+(t3-t2))
        policy.charge(row)
        pauses[k] = pauses[k]+1 if extend and row["steps"]<24 else 0
        bank.finish(k,batch,row)
        row.update(k=k,c=c,before=before,after=bank.read(k,test[0][k]),
                   recover=recover,extend=extend)
        rows.append(row)
        if k==tasks[-1]:
            obs = bank.close_cycle()
            trust.close(h,p,fc,obs)
            errors = [bank.read(j,test[0][j]) for j in range(5)]
            start = cycles[-1]["end"] if cycles else initial
            control = hw.stamp()
            if pair:
                record = pair[1]
                adjusted = [control[0]-record["ready"][0]+record["start"][0],control[1]]
                validate(pair,visits,seed,inverted,policy)
                pair = None
            else:
                adjusted = control
            policy.update(intervals,start,adjusted,obs)
            cycles.append(dict(mw=power_mw(),plan=policy.plan,control=control,cost_after=policy.cost,c=c,obs=obs,expert=expert,reg=fc["REG"],cal=fc["raw"],
                               pred=pred,errors=errors,budget=budget,end=stamp()))
            if short and c==8:
                break
    assert model.gate.index==sum(len(a["events"]) for a in rows)
    return dict(source=policy.source,seed=seed,trial=trial,flow=flow,group=g,initial=initial,cycles=cycles,
                rows=rows,opening=opening,closing=policy.state(),peak=torch.cuda.max_memory_allocated(),
                profiles=profiles_cpm,exam=assessment(bank,seed,test),pending=sorted(policy.pending),skipped=sorted(policy.skipped))


def order():
    rng = random.Random(202632)
    blocks = [(seed,f) for seed in range(3501,3511) for f in ("STR","IID")]
    rng.shuffle(blocks)
    for seed,flow in blocks:
        yield [(seed,flow,g) for g in rng.sample(GROUPS,5)]


def idle():
    start = hw.stamp()
    time.sleep(5.05)
    end = hw.stamp()
    assert end[0]>start[0] and end[1]-start[1]>=5
    return [start,end]


def collect(path,smoke=False):
    import gzip,os
    assert torch.cuda.device_count()==1
    hw.init(path)
    try:
        warm = run(3501,"STR","REVERSIBLE-META",short=not smoke)
        print("Warm-up",sum("probe" in c["plan"] for c in warm["cycles"]),warm["closing"]["n"],flush=True)
        if smoke:
            return
        meta = dict(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda,
                    cpm_sha256=hw.digest,protocol="c436efbf35686db20d9aa0d7aa0d96afa4123774")
        out = Path("blocchi")
        out.mkdir(exist_ok=True)
        info = Path("hardware.json")
        if info.exists():
            assert json.loads(info.read_bytes())==meta
        else:
            info.write_text(json.dumps(meta,indent=2)+"\n",newline="\n")
        for i,block in enumerate(order(),1):
            dest = out/f"{i:02}.json.gz"
            if dest.exists():
                with gzip.open(dest,"rt") as file:
                    runs=json.load(file)["runs"]
                assert [(r["seed"],r["flow"],r["group"]) for r in runs]==block
            else:
                start = idle()
                runs = []
                for key in block:
                    r = run(*key)
                    runs.append(r)
                    print(i,key,round((r["cycles"][-1]["end"][0]-r["initial"][0])/1000,2),flush=True)
                payload = dict(idle=[start,idle()],runs=runs)
                temp = dest.with_suffix(".tmp")
                with gzip.open(temp,"wt",encoding="utf8") as file:
                    json.dump(payload,file,separators=(",",":"),allow_nan=False)
                os.replace(temp,dest)
    finally:
        hw.checked(hw.nv.nvmlShutdown())


if __name__=="__main__":
    collect(sys.argv[1],"--smoke" in sys.argv)
