"""Ricostruzione offline. Non richiede CUDA o ParaTTT."""
import gzip, json, csv, itertools, sys
from pathlib import Path
import numpy as np
from dati import SEEDS, GROUPS, NOISE, order, dataset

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
    novel = np.array([bytes(a) not in seen for a in x])
    y = y[:,15:]
    ref = np.array(d["results"][GROUPS[2]]["p"])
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
    loss = d["train"]["loss"]
    assert len(loss)==32 and all(np.isfinite(loss)) and min(loss)>=0
    train.update(first=loss[0],last=loss[-1])
    rows,parts = [],[]
    for name,row in d["results"].items():
        p = np.array(row["p"])
        assert p.shape==(1024,22) and 0<=p.min()<=p.max()<=1 and 0<=row["drift"]<1e-4
        if name==GROUPS[0]:
            same = (np.diff(x,axis=1)%3)==((x[:,1]-x[:,0])%3)[:,None]
            l = np.where(same,.90,.05)
            z = l[:,13:-1]*l[:,14:]
            assert np.allclose(p,z/(z+1/9),atol=2e-7,rtol=0)
        m = measure(p,y,k,t)
        rows.append(dict(seed=seed,group=name,**m,novel=int(novel.sum()),novel_brier=float(((p[novel]-y[novel])**2).mean()),quality=1-m["brier"],mae_exact=float(abs(p-ref).mean()),
                         drift=row["drift"],**energy(row,8)))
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
    draws = np.random.default_rng(202635).integers(0,10,(10000,10))
    return dict(delta=float(diff.mean()),fraction=float(a.mean()/b.mean()-1) if b.mean() else None,
                p=float((abs((signs*diff).sum(1))>=abs(diff.sum())-1e-13).mean()),
                wins=int(sum(diff<0)),bounds=np.quantile(diff[draws].mean(1),[.025,.975]).tolist())


def summary(items):
    return {k:float(np.mean([i[k] for i in items if i[k] is not None])) for k in items[0]
            if k not in ("seed","group") and any(i[k] is not None for i in items)}


def analyze(out,folder=ROOT):
    rows,training,parts = [],[],[]
    for seed in SEEDS:
        d = read(seed,folder)
        if seed==3801:
            meta = d["hardware"]
        assert meta==d["hardware"]
        tr,rr,pp = audit(d,seed)
        training.append(tr)
        rows.extend(rr)
        parts.extend(pp)
    assert len(rows)==50 and len(parts)==350
    for name,data in [("costi",rows),("addestramento",training),("contesti",parts)]:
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
    main = report["comparisons"][GROUPS[2]+"/"+GROUPS[0]]
    criteria = dict(reduction=main["brier"]["fraction"]<=-.10,exact=main["brier"]["p"]<=.05,
                    false_alarm=main["false"]["delta"]<=.05,
                    energy=sum(values(GROUPS[2],"joules"))<=2*sum(values(GROUPS[0],"joules")))
    report["primary"] = dict(criteria=criteria,passed=all(criteria.values()))
    print(report["primary"])
    (out/"risultati.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",newline="\n")


if __name__=="__main__":
    analyze(Path.cwd(),Path.cwd())
