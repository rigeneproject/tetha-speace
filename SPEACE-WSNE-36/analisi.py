"""Ricostruzione offline. Non richiede CUDA o ParaTTT."""
import gzip, json, csv, itertools, sys
from pathlib import Path
import numpy as np
from dati import SEEDS, GROUPS, NOISE, order, dataset, design, select, OPEN

ROOT = Path(__file__).resolve().parent


def read(seed,folder=ROOT):
    with gzip.open(folder/"blocchi"/f"{seed}.json.gz","rt") as f:
        return json.load(f)


def measure(p,y,kind,onset):
    active = kind==0
    hit = (p>=.8)&y
    anyhit = hit.any(1)
    delay = np.where(anyhit,hit.argmax(1)+15-onset,37-onset)
    return dict(brier=float(((p-y)**2).mean()),false=float((p[~active]>=.8).any(1).mean()),
                detected=float(anyhit[active].mean()),early=float(((p>=.8)&~y)[active].any(1).mean()),
                latency=float(delay[anyhit].mean()) if anyhit.any() else None,
                penalized=float(delay[active].mean()))


def audit(d,seed):
    assert d["seed"]==seed and list(d["results"])==order(seed)
    x,y,k,t,noise = dataset(seed)
    seen = set(map(bytes,dataset(seed,True)[0]))
    cx,cy = dataset(seed,2)[:2]
    seen.update(map(bytes,cx))
    novel = np.array([bytes(a) not in seen for a in x])
    y = y[:,15:]
    ref = np.array(d["results"][GROUPS[1]]["p"])
    def early(x):
        z = np.pad((np.diff(x,axis=1)*((x[:,1]-x[:,0])%3)[:,None])%3,((0,0),(1,0)))
        l = (z==1).astype(np.float32)*.85+.05
        a = l[:,1:]*l[:,:-1]
        return np.pad(a/(a+np.float32(1/9)),((0,0),(1,0)))
    base = early(x)
    p0 = np.array(d["results"][GROUPS[0]]["p"])
    np.testing.assert_allclose(base[:,15:],p0,atol=2e-7)
    base[:,15:] = p0
    powers = []
    for a,b in d["idle"]:
        assert b[0]>a[0] and b[1]-a[1]>=5
        powers.append(((a[1]+b[1])/2,(b[0]-a[0])/1000/(b[1]-a[1])))
    last = d["idle"][0][1]
    def energy(row,reps):
        nonlocal last
        a,b = row["start"],row["end"]
        assert last[0]<=a[0]<=b[0] and last[1]<=a[1]<b[1]
        last = b
        sec = (b[1]-a[1])/reps
        joules = (b[0]-a[0])/1000/reps
        (lo,u),(hi,v) = powers
        bg = u+(v-u)*((a[1]+b[1])/2-lo)/(hi-lo)
        return dict(seconds=sec,joules=joules,net=joules-sec*bg,background=bg,peak_mib=row["peak"]/2**20)
    train = energy(d["train"],1)
    cal = d["cal"]
    train.update({"cal_"+key:v for key,v in energy(cal,1).items()})
    cp = np.column_stack((cal["prefix"],cal["early"]))
    np.testing.assert_allclose(cp,early(cx),atol=2e-7)
    q = np.array(cal["picard"])
    assert q.shape==(1024,22) and 0<=q.min()<=q.max()<=1
    X = np.vstack([design(cx,cp,c) for c in OPEN])
    diff = (cp[:,15:]-cy[:,15:])**2-(q-cy[:,15:])**2
    target = np.concatenate([diff[:,c-16:].mean(1) for c in OPEN])
    w = np.array(cal["weights"])
    np.testing.assert_allclose((X.T@X+np.eye(66))@w,X.T@target,atol=1e-8)
    loss = d["train"]["loss"]
    assert len(loss)==32 and all(np.isfinite(loss)) and min(loss)>=0
    train.update(first=loss[0],last=loss[-1])
    rows,parts = [],[]
    for name,row in d["results"].items():
        p = np.array(row["p"])
        assert p.shape==(1024,22) and 0<=p.min()<=p.max()<=1 and 0<=row["drift"]<1e-4
        g = GROUPS.index(name)
        assert row["reps"]==(256 if g==0 else 8)
        if g<2:
            first = np.full(len(x),g)
            calls = g*8
            assert row["scores"] is None
        else:
            first,scores = select(x,base,g,w)
            np.testing.assert_allclose(scores,row["scores"],atol=1e-10)
            calls = sum((int(sum(first==c))+127)//128 for c in OPEN)
        np.testing.assert_array_equal(first,row["first"])
        assert calls==row["calls"]
        mask = (first[:,None]>0)&(np.arange(16,38)>=first[:,None])
        np.testing.assert_allclose(p,np.where(mask,ref,p0),atol=1e-5)
        m = measure(p,y,k,t)
        rows.append(dict(seed=seed,group=name,**m,novel=int(novel.sum()),novel_brier=float(((p[novel]-y[novel])**2).mean()),quality=1-m["brier"],mae_picard=float(abs(p-ref).mean()),
                         false_early=int(((k!=0)&((p>=.8)&~mask).any(1)).sum()),
                         activation=float((first>0).mean()),calls=calls,
                         at19=int(sum(first==19)),at25=int(sum(first==25)),at31=int(sum(first==31)),
                         realized=float(((p0-y)**2-(p-y)**2).mean()),
                         drift=row["drift"],**energy(row,row["reps"])))
        for field,arr,names in [("regime",k,["ABA","ABC","IID"]),("noise",noise,NOISE)]:
            for j,label in enumerate(names):
                ix = arr==j
                parts.append(dict(seed=seed,group=name,field=field,level=label,n=int(ix.sum()),
                                  brier=float(((p[ix]-y[ix])**2).mean()),alarm=float((p[ix]>=.8).any(1).mean())))
    assert all(a<=b for a,b in zip(last,d["idle"][1][0]))
    return dict(seed=seed,**train),rows,parts


def contrast(a,b):
    a,b = np.array(a),np.array(b)
    diff = a-b
    signs = np.array(list(itertools.product([-1,1],repeat=10)))
    draws = np.random.default_rng(202636).integers(0,10,(10000,10))
    return dict(delta=float(diff.mean()),fraction=float(a.mean()/b.mean()-1) if b.mean() else None,
                p=float((abs((signs*diff).sum(1))>=abs(diff.sum())-1e-13).mean()),
                wins=int(sum(diff<0)),bounds=np.quantile(diff[draws].mean(1),[.025,.975]).tolist())


def summary(items):
    return {k:float(np.mean([i[k] for i in items if i[k] is not None])) for k in items[0]
            if k not in ("seed","group") and any(i[k] is not None for i in items)}


def decisions(d,seed):
    """Diagnostica descrittiva sulle sequenze ancora selezionabili."""
    _,y,k,*_ = dataset(seed)
    early,picard = [np.array(d["results"][g]["p"]) for g in GROUPS[:2]]
    gain = (early-y[:,15:])**2-(picard-y[:,15:])**2
    for g in GROUPS[2:]:
        r = d["results"][g]
        first = np.array(r["first"])
        for j,c in enumerate(OPEN):
            active = (first==0)|(first>=c)
            delta = gain[:,c-16:].mean(1)
            for accept in (True,False):
                subset = active&((first==c)==accept)
                estimate = np.array(r["scores"])[subset,j]
                yield dict(seed=seed,group=g,cycle=c,accept=int(accept),n=int(subset.sum()),
                           gain_sum=float(delta[subset].sum()),positive=int((delta[subset]>0).sum()),
                           estimate_sum=float(estimate.sum()) if g==GROUPS[4] else None)


def analyze(out,folder=ROOT):
    rows,training,parts,actions = [],[],[],[]
    for seed in SEEDS:
        d = read(seed,folder)
        if seed==3901:
            meta = d["hardware"]
        assert meta==d["hardware"]
        tr,rr,pp = audit(d,seed)
        actions.extend(decisions(d,seed))
        training.append(tr)
        rows.extend(rr)
        parts.extend(pp)
    assert len(rows)==50 and len(parts)==350
    for name,data in [("costi",rows),("addestramento",training),("contesti",parts),("decisioni",actions)]:
        with (out/(name+".csv")).open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
    report = dict(hardware=meta,training=summary(training),ALL={},comparisons={})
    def values(g,key):
        return [r[key] for r in rows if r["group"]==g]
    for g in GROUPS:
        report["ALL"][g] = dict(mean=summary([r for r in rows if r["group"]==g]),
                                median_j=float(np.median(values(g,"joules"))))
    for g,h in itertools.combinations(GROUPS,2):
        report["comparisons"][h+"/"+g] = {key:contrast(values(h,key),values(g,key)) for key in
            ["brier","false","detected","penalized","joules","seconds"]}
    main = report["comparisons"][GROUPS[4]+"/"+GROUPS[1]]
    criteria = dict(energy=main["joules"]["fraction"]<=-.30,exact=main["joules"]["p"]<=.05,
                    brier=main["brier"]["delta"]<=.005,false_alarm=main["false"]["delta"]<=.05,
                    detected=main["detected"]["delta"]>=-.05)
    saving = -main["joules"]["delta"]
    report["break_even_batches"] = report["training"]["cal_joules"]/saving if saving>0 else None
    report["primary"] = dict(criteria=criteria,passed=all(criteria.values()))
    print(report["primary"])
    (out/"risultati.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",newline="\n")


if __name__=="__main__":
    analyze(Path.cwd(),Path.cwd())
