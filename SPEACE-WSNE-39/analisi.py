"""Ricostruzione offline. Non richiede CUDA o ParaTTT."""
import gzip, json, csv, itertools, sys
from pathlib import Path
import numpy as np
from dati import SEEDS,GROUPS,SIZES,order,dataset,candidates,checks,risks,sparse,tune,update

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


def early(x):
    z = np.pad((np.diff(x,axis=1)*((x[:,1]-x[:,0])%3)[:,None])%3,((0,0),(1,0)))
    l = (z==1).astype(np.float32)*.85+.05
    a = l[:,1:]*l[:,:-1]
    return np.pad(a/(a+np.float32(1/9)),((0,0),(1,0)))


def audit(d,seed):
    assert d["seed"]==seed and len(d["episodes"])==6
    cx,cy = dataset(seed,2)[:2]
    cp,q = [np.array(arr,dtype=np.float32) for arr in d["cal"]]
    np.testing.assert_allclose(cp,early(cx),atol=2e-7)
    assert q.shape==(1024,22) and 0<=q.min()<=q.max()<=1
    seen = set(map(bytes,dataset(seed,True)[0]))
    seen.update(map(bytes,cx))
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
    risk = d["risk"]
    train.update({"risk_"+k:v for k,v in energy(risk,1).items()})
    A,z = candidates(cx,cp,cy)
    assert risk["count"]==len(z)
    v = np.array(risk["weights"])
    np.testing.assert_allclose((A.T@A+np.eye(66))@v,A.T@z,atol=1e-8)
    memory = [None]*5
    cumulative = [0.]*5
    rows = []
    for i,ep in enumerate(d["episodes"]):
        size = SIZES[i]
        assert ep["size"]==size and list(ep["results"])==order(seed,i)
        profile = energy(ep["profile"],1)
        unit = profile["joules"]/64
        assert unit>0
        x,y,k,t,_ = dataset(seed,i+3)
        novel = np.array([bytes(a) not in seen for a in x])
        e,ref = [np.array(a,dtype=np.float32) for a in ep["ref"]]
        np.testing.assert_allclose(e,early(x),atol=2e-7)
        assert ref.shape==(1024,22) and 0<=ref.min()<=ref.max()<=1
        r = risks(x,e,v)
        for name,row in ep["results"].items():
            g = GROUPS.index(name)
            request = bool(g and memory[g] is None)
            price = unit if request else memory[g]
            assert row["request"]==request and row["price"]==price
            a = b = None
            if g:
                selection = energy(row["selection"],1)
                pair,_ = tune(cx,cp,q,cy,v,price)
                a,b = pair
                assert list(pair)==row["pair"]
                first,mask,local = sparse(e[:,15:],r,pair)
            else:
                assert row["pair"] is None and row["selection"] is None
                selection = dict(joules=0.,seconds=0.,net=0.)
                first,mask = checks(x,e,v)
                local = e[:,15:]
            np.testing.assert_array_equal(mask,row["mask"])
            count = int((first>0).sum())
            calls = (count+127)//128
            assert calls==row["calls"]
            expected = np.where(mask,np.minimum(e[:,15:],ref),local)
            p = np.array(row["p"])
            assert p.shape==(1024,22) and 0<=p.min()<=p.max()<=1
            np.testing.assert_allclose(p,expected,atol=1e-5)
            np.testing.assert_array_equal(p>=.8,expected>=.8)
            ev = energy(row["ev"],4)
            memory[g] = update(g,price,ev["joules"],calls)
            assert memory[g]==row["state"]
            cost = {key:ev[key]+selection[key]+request*profile[key] for key in ("seconds","joules","net")}
            cumulative[g] += cost["joules"]
            m = measure(p,y[:,15:],k,t)
            # Confronto descrittivo, solo dopo aver ricostruito la decisione.
            aware = ep["results"][GROUPS[1]]
            same = int(row["pair"]==aware["pair"]) if g else None
            changed = float(((p>=.8)!=(np.array(aware["p"])>=.8)).any(1).mean())
            if same:
                assert np.array_equal(p,aware["p"])
            previous = d["episodes"][i-1]["results"][name] if i else None
            switch = int(row["pair"]!=previous["pair"]) if g and i else None
            rows.append(dict(seed=seed,group=name,episode=i+1,size=size,**m,quality=1-m["brier"],
                             novel=int(sum(novel)),novel_brier=float(((p[novel]-y[novel,15:])**2).mean()),
                             a=a,b=b,same=same,changed=changed,switch=switch,request=int(request),price=price,unit=unit,
                             price_error=abs(price/unit-1) if g else None,
                             observed=ev["joules"]/calls if calls else None,
                             activation=count/1024,calls=calls,physical=(count+size-1)//size,
                             checks=int(mask.sum()),eval_j=ev["joules"],eval_s=ev["seconds"],
                             eval_net=ev["net"],peak_mib=ev["peak_mib"],selection_j=selection["joules"],
                             selection_net=selection["net"],profile_j=request*profile["joules"],
                             cumulative=cumulative[g],**cost))
    assert all(a<=b for a,b in zip(last,d["idle"][1][0]))
    return dict(seed=seed,**train),rows


def contrast(a,b):
    a,b = np.array(a),np.array(b)
    diff = a-b
    signs = np.array(list(itertools.product([-1,1],repeat=10)))
    draws = np.random.default_rng(202639).integers(0,10,(10000,10))
    return dict(delta=float(diff.mean()),fraction=float(a.mean()/b.mean()-1) if b.mean() else None,
                p=float((abs((signs*diff).sum(1))>=abs(diff.sum())-1e-13).mean()),
                wins=int(sum(diff<0)),bounds=np.quantile(diff[draws].mean(1),[.025,.975]).tolist())


def summary(items):
    return {k:float(np.mean([i[k] for i in items if i[k] is not None])) for k in items[0]
            if k not in ("seed","group") and any(i[k] is not None for i in items)}


def analyze(out,folder=ROOT):
    training,episodes,rows = [],[],[]
    for seed in SEEDS:
        d = read(seed,folder)
        if seed==4201:
            meta = d["hardware"]
        assert meta==d["hardware"]
        tr,rr = audit(d,seed)
        training.append(tr)
        episodes.extend(rr)
        for g in GROUPS:
            seq = [r for r in rr if r["group"]==g]
            means = summary(seq)
            total = seq[-1]["cumulative"]
            rows.append(dict(seed=seed,group=g,total=total,full=total+tr["joules"]+tr["risk_joules"],
                             profiles=sum(r["request"] for r in seq),
                             **{k:means.get(k) for k in seq[0] if k not in
                                ("seed","group","episode","size","cumulative")}))
    assert len(rows)==50 and len(episodes)==300
    for name,data in [("costi",rows),("addestramento",training),("episodi",episodes)]:
        with (out/(name+".csv")).open("w",newline="") as f:
            writer = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
    report = dict(hardware=meta,training=summary(training),ALL={},comparisons={})
    def values(g,key):
        return [r[key] for r in rows if r["group"]==g]
    for g in GROUPS:
        report["ALL"][g] = dict(mean=summary([r for r in rows if r["group"]==g]),
            episodes=[summary([r for r in episodes if r["group"]==g and r["episode"]==i]) for i in range(1,7)])
    for g,h in itertools.combinations(GROUPS,2):
        report["comparisons"][h+"/"+g] = {key:contrast(values(h,key),values(g,key)) for key in
            ["brier","false","detected","penalized","total","full","seconds","eval_j"]}
    main = report["comparisons"][GROUPS[4]+"/"+GROUPS[1]]
    criteria = dict(energy=main["total"]["fraction"]<=-.30,exact=main["total"]["p"]<=.05,
                    brier=main["brier"]["delta"]<=.005,false_alarm=main["false"]["delta"]<=.03,
                    detected=main["detected"]["delta"]>=-.03)
    report["primary"] = dict(criteria=criteria,passed=all(criteria.values()))
    print(report["primary"])
    (out/"risultati.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",newline="\n")


if __name__=="__main__":
    analyze(Path.cwd(),Path.cwd())
