"""WSNE-24. Confronto delle politiche con feedback dopo almeno tre cicli."""
import json
import random
import sys
import time
from pathlib import Path
import torch
import runtime24 as hw
from runtime24 import (Controller,Arbitration,BASE,schedule,controls,evaluation,propose,
                       assessment,profiles,allocate,quota,stream,Preventive,Hazard,prevention)
from politica import Delayed

GROUPS = ["SEL","STEP","DELAY","HIST","META"]


def run(seed,flow,g,short=False,replay=None):
    cpu = replay is not None
    device = "cpu" if cpu else "cuda"
    stamp = (lambda:(0,time.perf_counter())) if cpu else hw.stamp
    if not cpu:
        torch.cuda.reset_peak_memory_stats()
    initial = stamp()
    trial = 51+(seed-2701)%3
    genome = json.loads((BASE/"politiche.json").read_text())[str(trial)]["genome"]
    model = Preventive(seed,genome,"FG")
    bank = Controller(model,"CAL24")
    bank.trust = trust = Arbitration()
    if not cpu:
        hw.move(bank)
    test = [x.to(device) for x in evaluation(seed)]
    rng = torch.Generator().manual_seed(920000+seed)
    events = schedule(seed,flow)
    inverted = set()
    rows,cycles = [],[]
    profiles_cpm = replay["profiles"] if cpu else {
        m:propose("quota-"+m,profiles[m]["mean"]) for m in ("REG24","META")}
    full,low = [profiles_cpm[m]["ranking"][0]["estimated_j"] for m in ("REG24","META")]
    total = 0.
    previous_visit = [0]*5
    pauses = [0]*5
    hazard = Hazard()
    policy = Delayed(g)
    for c,k,batch,idx,tasks in stream(seed,flow):
        if not rows or rows[-1]["c"]!=c:
            spent = (cycles[-1]["end"][0]-initial[0])/1000 if cycles else 0.
            hazard.observe(tasks)
            for missing in {3,4}-set(tasks):
                model.memory.pop(missing,None)
            budget = (replay["cycles"][c-1]["budget"] if cpu else
                      allocate("SEL",quota(seed-300,c),len(tasks),full,low/full,total-spent))
            total += budget["grant"]
            h = bank.history[:]
            p,fc = trust.predict(h)
            expert = trust.expert
            pred = fc["CAL"]
            if c in events:
                inverted.symmetric_difference_update([events[c]])
        batch = batch.to(device)
        known = k in bank.seen
        row = bank.start(k,batch[:16])
        before = bank.read(k,test[0][k])
        recover = known and (row["signal"]>.08 or row["changed"] and not row["created"])
        probability = pred[k] if k<3 else 0.
        gap = known and c-previous_visit[k]>1
        risk = known and (gap or (min(row["scores"])>.02 and probability<.5))
        extend = known and not recover and row["mature"]>=2 and pauses[k]<budget["limit"]
        step = prevention(g,k,model,row,hazard,pred,budget,low/full)
        reserve = policy.visit(k,c,row,extend and not risk,pred,budget["effective"],low/full)
        reserved = risk or step or reserve
        eligible = (recover or extend) and not reserved
        row.update(risk=risk,candidate=step,gap=gap,reserved=reserved,eligible=eligible)
        previous_visit[k] = c
        check = controls(rng,k,k in inverted)
        target = None
        if cpu:
            ref = replay["rows"][len(rows)]
            assert (ref["c"],ref["k"])==(c,k)
            eligible,target = ref["eligible"],ref["steps"]
        row.update(model.train_budget(k,batch,idx,"AUTO" if eligible else "FULL",
                                      check.to(device) if eligible else None,min(row["scores"]),
                                      replay_steps=target))
        assert not cpu or target==row["steps"]
        pauses[k] = pauses[k]+1 if extend and row["steps"]<24 else 0
        bank.finish(k,batch,row)
        row.update(k=k,c=c,before=before,after=bank.read(k,test[0][k]),
                   recover=recover,extend=extend)
        rows.append(row)
        if k==tasks[-1]:
            obs = bank.close_cycle()
            trust.close(h,p,fc,obs)
            errors = [bank.read(j,test[0][j]) for j in range(5)]
            cycles.append(dict(c=c,obs=obs,expert=expert,reg=fc["REG"],cal=fc["raw"],
                               pred=pred,errors=errors,budget=budget,end=stamp()))
            if short and c==8:
                break
    assert model.gate.index==sum(len(a["events"]) for a in rows)
    return dict(seed=seed,trial=trial,flow=flow,group=g,initial=initial,cycles=cycles,
                rows=rows,peak=0 if cpu else torch.cuda.max_memory_allocated(),
                profiles=profiles_cpm,exam=assessment(bank,seed,test),pending=sorted(policy.pending))


def order():
    rng = random.Random(202624)
    keys = [(s,f) for s in range(2701,2711) for f in ("STR","IID")]
    rng.shuffle(keys)
    blocks = [[(s,f,g) for g in rng.sample(GROUPS,len(GROUPS))] for s,f in keys]
    assert len({key for block in blocks for key in block})==100
    return blocks


def idle():
    start = hw.stamp()
    time.sleep(5.05)
    end = hw.stamp()
    assert end[0]>start[0] and end[1]-start[1]>=5
    return [start,end]


def collect(path):
    assert torch.cuda.device_count()==1
    hw.init(path)
    try:
        run(2700,"STR","META",True)
        print("Warm-up completato",flush=True)
        meta = dict(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda,
                    cpm_sha256=hw.digest if path else None,protocol="793731fe8b52a334ce0e5b22b175f015eda06dae")
        with open("hardware.json","x",newline="\n") as out:
            json.dump(meta,out,indent=2)
        with open("sequenze.jsonl","x",newline="\n") as out, open("fondo.jsonl","x",newline="\n") as log:
            for i,block in enumerate(order(),1):
                start = idle()
                for key in block:
                    r = run(*key)
                    out.write(json.dumps(r,separators=(",",":"),allow_nan=False)+"\n")
                    out.flush()
                    print(i,key,(r["cycles"][-1]["end"][0]-r["initial"][0])/1000,flush=True)
                log.write(json.dumps([start,idle()])+"\n")
                log.flush()
    finally:
        hw.checked(hw.nv.nvmlShutdown())


if __name__=="__main__":
    collect(sys.argv[1] if len(sys.argv)>1 else None)
