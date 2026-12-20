"""Audit dei calendari e delle protezioni e confronti appaiati WSNE-34."""
import json, random
from pathlib import Path
import numpy as np

seeds = range(3701,3711)
groups = "RESET-META TIMER-META RETURN-META EARLY-RETURN-META CAUSAL-RETURN-META".split()
flows = ("STR","IID")
values,first = {},{}

def detect(h):
    if len(h)>=3 and h[-3:]==[h[-1]]*3 and h[-1]!=None:
        return 1
    for p in (2,3,4,5):
        seq = h[-2*p:]
        if len(seq)==2*p and None not in seq and len(set(seq))>1 and seq==seq[:p]*2:
            return p
    return 0

def predictions(h,log):
    table = {}
    for n in (2,5,12):
        counts = np.array([h[-n:].count(j)+1 for j in range(3)])
        table[str(n)] = counts/counts.sum()
    table["mean"] = np.mean(list(table.values()),axis=0)
    period = detect(h)
    table["REG"] = (.85*np.eye(3)[h[-period]]+.05 if period else (table["mean"]+1/3)/2)
    table["CAL"] = np.full(3,1/3)
    if period:
        motif = h[-period:]
        def reliability(items):
            return (1+sum(a==b for a,b in items))/(3+len(items))
        local = [(a[0],b) for a,b in log if a==motif]
        same = [(a[0],b) for a,b in log if len(a)==period]
        recent = []
        for a,b in reversed(log):
            if len(a)!=period:
                break
            recent.append((a[0],b))
        p = max(1/3,(reliability(local)+reliability(same)+2*reliability(recent))/4)
        table["CAL"][:] = (1-p)/2
        table["CAL"][motif[0]] = p
    return period,table


import sys
prev = Path(__file__).resolve().parents[1]/"SPEACE-WSNE-19"
sys.path.insert(0,str(prev))
from verifica_energia import audit
sys.path.insert(0,str(prev.parent/"SPEACE-WSNE-24"))
from verifica24 import energy_metrics,power_bounds
sys.path.insert(0,str(prev.parent/"SPEACE-WSNE-25"))
from verifica34 import GateAudit
from bilancio import check_run
ledger,actions,memory_rows = [],[],[]
ref = json.loads((prev.parent/"SPEACE-WSNE-25"/"risultati.json").read_bytes())["ALL"]
import gzip
from itertools import product
partial = "--partial" in sys.argv
blocks = sorted(Path("blocchi").glob("*.json.gz"))
assert partial or len(blocks)==20
assert blocks and len(blocks)<=20
idle,feedback,effects = [],[],[]
thresholds,sensitivity = [],[]
rng = random.Random(202634)
pairs = [(seed,f) for seed in seeds for f in flows]
rng.shuffle(pairs)
pairs_order = pairs.copy()
order = [(seed,f,g) for seed,f in pairs for g in rng.sample(groups,5)]
assert len(set(order))==100
timeline,episodes,forecasts = [],[],[]
source = json.loads((prev.parent/"SPEACE-WSNE-20"/"risultati.json").read_text())["ALL"]
full,low = [source[m]["mean"]["joules"] for m in ("REG24","META")]
for block_id,path in enumerate(blocks,1):
    assert path.name==f"{block_id:02}.json.gz"
    with gzip.open(path,"rt",encoding="utf8") as file:
        block = json.load(file)
    idle.append(block["idle"])
    assert len(block["runs"])==5
    last_end = block["idle"][0][1]
    for r in block["runs"]:
        s,t,flow,g = trajectory = r["seed"],r["trial"],r["flow"],r["group"]
        assert trajectory not in values and (s,flow,g)==order[len(values)]
        assert t==51+(s-3701)%3
        assert all(x<=y for x,y in zip(last_end,r["initial"]))
        last_end = r["cycles"][-1]["end"]
        energy,seconds = (np.diff([r["initial"]]+[u["end"] for u in r["cycles"]],axis=0)).T
        assert min(energy)>=0 and min(seconds)>0 and energy.sum()>0
        extra = energy_metrics(r,idle[len(values)//5],energy,seconds)
        unit = (ref["CF"]["mean"]["joules"]-ref["META"]["mean"]["joules"])/ref["CF"]["mean"]["choices"]
        observer = GateAudit(r,max(0.,unit)*179/full)
        ledger.extend(check_run(r,unit,full/179))
        src = r["source"] or {}
        memory_rows.append([s,flow,g,"".join(map(str,src["motif"] or [])),src["found"],src["sleep"],
                            src["wake"],src["count"],src["wake"]-28 if flow=="STR" and src["wake"] else None])
        for i in range(0,36,3):
            window = [v["plan"]["assignment"] for v in r["cycles"][i:i+3]]
            a = window[0]
            state = a["state"]
            prior_p = .75 if a["prior"]>0 else .25 if a["prior"]<0 else .5
            q = r["cycles"][i]["plan"].get("probe",{})
            extra_steps = sum(map(sum,q["arms"])) if "start" in q else 0
            extra_j = (q["end"][0]-q["start"][0])/1000 if "start" in q else 0.
            actions.append([s,flow,g,i+1,*a["x"][1:],a["value"],a["p"],a["draw"],a["action"],
                            *(v["utility"] for v in window),window[-1]["target"],
                            a["prior"],prior_p,state["found"],state["sleep"],state["wake"],int(a["dormant"]),
                            int(a["action"]!=int(a["draw"]<prior_p)),a["posterior"],q.get("saved"),q.get("delta"),
                            q.get("gain"),q.get("audit"),extra_steps,extra_j])
        pauses = [0]*5
        for method in ("REG24","META","old_CF","old_META"):
            item = r["profiles"][method]
            assert item["mode"]=="adaptive" and item["status"]=="PROPOSAL"
            a = item["ranking"][0]
            m = ref[method[4:]]["mean"] if method.startswith("old_") else source[method]["mean"]
            assert a["estimated_j"]==m["joules"] and a["expected_s"]==m["seconds"]
            assert a["quality"]==m["quality"]
            assert abs(a["score"]-m["quality"]/(1+m["seconds"]/30+m["joules"]/3000))<1e-10
        shares = [1.]*4+[.8]*3
        levels = [.40,.65,.50]*4
        shares += [v for level in levels[(s-3701)%3:][:6] for v in [level]*5]
        present = {c:{0,1,2} for c in range(1,38)}
        for j in (3,4):
            draw = random.Random(100000+s*10+j)
            start = 1
            while start<=37:
                length = draw.choice([4,5,6,7])
                for day in range(start,min(38,start+length)):
                    present[day].add(j)
                start += length+3
        grants = np.array(shares)*np.array([len(v) for v in present.values()])*full/179
        anchors = set()
        age = {3:0,4:0}
        observations = []
        balance = (grants-energy/1000).cumsum()
        seen_cycle = {}
        gaps = []
        rows = r["rows"]
        sequence = [(c,(s-1-i)%5) for c in range(1,38) for i in range(5)]
        assert [(a["c"],a["k"]) for a in rows]==[(c,k) for c,k in sequence if k in present[c]]
        prefix = [a["after"] for a in rows[:5]]
        assert first.setdefault((s,t),prefix)==prefix
        index = {(a["c"],a["k"]):a for a in rows}
        last,memory,maps,streak = {},set(),{},[0]*5
        wait,theta,potential,prev = 0,.35,0.,0.
        cap,mature = 2,[0]*5
        slots,archive = [0]*5,set()
        # Ricostruzione delle statistiche senza chiamare il controllore.
        current,cached = [(-1,0)]*5,{}
        costs,utility = {},[0.]*5
        history = []
        log = []
        pred = r['cycles']
        assert len(pred)==37
        for i,a in enumerate(rows):
            c,k = a["c"],a["k"]
            if not i or rows[i-1]["c"]!=c:
                memory.intersection_update(present[c])
                for task in (3,4):
                    if age[task]:
                        observations.append((age[task],int(task not in present[c])))
                    age[task] = age[task]+1 if task in present[c] else 0
                p0,fc = predictions(history,log)
                cycle = pred[c-1]
                assert cycle["c"]==c
                b = cycle["budget"]
                opening = balance[c-2] if c>1 else 0
                share = shares[c-1]
                adj = np.clip(opening*.25*share/grants[c-1],-.2,.2)
                effective = share+adj
                np.testing.assert_allclose([b["share"],b["grant"],b["balance"],b["effective"]],
                                           [share,grants[c-1],opening,effective],atol=1e-9)
                pause_limit = 6 if effective<low/full-.07 else 1 if effective>low/full+.07 else 2
                assert pause_limit==b["limit"]
                expert = "CAL"
                if len(gaps)>=2 and np.mean(gaps[-6:])>.005:
                    expert = "REG"
                assert cycle["expert"]==expert
                np.testing.assert_allclose([cycle["reg"],cycle["cal"],cycle["pred"]],
                                           [fc["REG"],fc["CAL"],fc[expert]],atol=1e-10)
            scores = a["scores"]
            assert len(scores)==1+(k in archive)
            assert a["mature"]==mature[k]
            chosen = int(np.argmin(scores))
            signal = scores[slots[k]]
            assert signal==a["signal"]
            contest = a["contest"]
            denied = None
            expected = k in last and k not in archive and scores[0]>.08 and mature[k]>=2 and len(archive)==cap
            assert expected==(contest is not None)
            if k in last and k not in archive and scores[0]>.08:
                if mature[k]<2:
                    denied = "immature"
                elif len(archive)==cap:
                    pool = dict(cached)
                    pool[k] = current[k]
                    p = np.mean([b["signal"]>.08 for b in rows[max(0,i-10):i]])
                    assert len(pool)==3
                    assert set(map(int,contest["bids"]))==set(pool)
                    lag = detect(history+[k]) if k<3 else 0
                    assert lag==contest["lag"]
                    computed,base = {},{}
                    for j,(when,hits) in pool.items():

                        combined = .75/(5+i-when)+.15*hits/(hits+3)
                        combined += .5*costs[j]+.2*utility[j]+.25*p*(utility[j]-costs[j])
                        base[j] = combined
                        computed[j] = combined
                        if lag:
                            dist = predictions(history+[k],log)[1][expert]
                            if max(dist)>=.5:
                                computed[j] = .4*combined+.6*(dist[j] if j<3 else 0.)
                    assert contest["mix"]==min(base,key=lambda j:(base[j],pool[j][0],j))
                    for j in pool:
                        assert abs(computed[j]-contest["bids"][str(j)])<1e-10
                    victim = min(pool,key=lambda j:(computed[j],pool[j][0],j))
                    assert victim==contest["loser"]
                    if victim==k:
                        denied = "full"
                    else:
                        chosen = 1
                        slots[victim] = 0
                        archive.remove(victim)
                        del cached[victim]
                else:
                    chosen = 1
            assert denied==a["denied"]
            assert a["slot"]==chosen and a["changed"]==(chosen!=slots[k])
            assert a["created"]==(a["changed"] and k not in archive)
            if a["changed"]:
                current[k],cached[k] = cached.get(k,(-1,0)),current[k]
                mature[k] = 0
                slots[k] = chosen
                archive.add(k)
                memory.discard(k)
                maps.pop(k,None)
                last.pop(k,None)
                streak[k] = 0
            limit = max(.08,3*last[k]) if k in last else None
            alarm = limit is not None and a["train_before"]>limit
            assert a["threshold"]==limit and a["alarm"]==alarm
            assert not a["restore"] and not a["residual"] and a["old_mse"] is None
            release = alarm and k in maps
            assert a["release"]==release
            if release:
                del maps[k]
            assert a["protected"]==sorted(maps) and a["active"]==sorted(memory-{k})
            memory.add(k)
            assert memory<=present[c]
            assert a["recover"]==(k in costs and (signal>.08 or a["changed"] and not a["created"]))
            prob = fc[expert][k] if k<3 else 0
            gap = k in seen_cycle and c-seen_cycle[k]>1
            risk = k in seen_cycle and (gap or (min(scores)>.02 and prob<.5))
            assert a["gap"]==gap and a["risk"]==risk
            anchors.discard(k)
            assert a["extra"]==sorted(anchors)
            prevent = False
            if k>=3:
                samples = [y for n,y in observations if n==age[k]]
                forecast = (1+sum(samples))/(5+len(samples))
                assert a["age"]==age[k] and forecast==a["hazard"]
                if 8<=c<=36 and g=="RESET-META" and flow=="STR":
                    base_rate = (1+sum(y for _,y in observations))/(5+len(observations))
                    forecasts.append([s,c,k,age[k],forecast,base_rate,int(k not in present[c+1])])
            assert prevent==a["candidate"]
            seen_cycle[k] = c
            stable = k in costs and not a["recover"] and a["mature"]>=2
            extend = stable and pauses[k]<pause_limit
            observer.relative_cost = a["cost_j"]*179/full
            reserve = observer.step(a,extend and not risk,max(fc[expert]),effective,low/full)
            assert a["reserved"]==(risk or prevent or reserve)
            assert a["extend"]==extend
            assert a["eligible"]==((a["recover"] or extend) and not a["reserved"])

            pauses[k] = pauses[k]+1 if a["extend"] and a["steps"]<24 else 0
            assert len(a["events"])==(a["steps"]//8 if i else 0)
            for d,fire,blocked,eligible,v,h,*q in a["events"]:
                assert min(q)>=0 and sum(q)==32 and 0<=d<=1
                potential=.6*potential+.4*d
                assert abs(v-potential)<1e-10 and abs(theta-h)<1e-10
                assert blocked==(wait>0) and eligible==(min(prev,d)>=.2 and v>=h)
                assert fire==(eligible and not blocked)
                wait = 2 if fire else max(0,wait-1)
                theta = min(.75,max(.15,theta+(.03 if fire else -.01)))
                if fire:
                    potential=0
                prev=d
            last[k] = a["train_after"]
            streak[k] = (1 if alarm else streak[k]+1) if last[k]<=.04 else 0
            assert a["streak"]==streak[k]
            save = streak[k]>=3 and a["steps"]>0
            assert a["save"]==save
            if save:
                maps[k]=.8*maps.get(k,0)+1
            assert a["maps"]==sorted(maps)
            assert set(map(int,a["mass"]))==set(maps)
            assert all(abs(maps[int(j)]-v)<1e-4 for j,v in a["mass"].items())
            assert len(archive)==a["peak"]<=cap
            mature[k] = mature[k]+1 if last[k]<=.04 else 0
            f = a["fusion"]
            assert (f is not None)==(k in archive)
            if f:
                accepted = f["distance"]<=.02 and f["error"]<=.04 and f["error"]<=f["active"]+.003
                assert accepted==f["accept"]
                if accepted:
                    archive.remove(k)
                    slots[k] = 0
                    maps.pop(k,None)
                    streak[k] = 0
                    last[k] = a["merged_train"]
            if k not in archive:
                cached.pop(k,None)
            assert set(cached)==archive and len(archive)==a["used"]
            if k in costs:
                reward = min(signal/.25,1)*max(0,1-a["train_after"]/.08)
                utility[k] = .65*utility[k]+.35*reward
            if k not in costs or (signal>.08 and (not a["changed"] or a["created"])):
                v8 = a["train8"]/(a["train8"]+.02)
                costs[k] = (costs.get(k,v8)+v8)/2
            current[k] = i,current[k][1]+1
            if i==len(rows)-1 or rows[i+1]["c"]!=c:
                signals = {b["k"]:b["signal"] for b in rows[max(0,i-4):i+1] if b["c"]==c and b["k"]<3}
                top = max(signals,key=signals.get)
                obs = top if c>1 and signals[top]>.08 else None
                assert obs==pred[c-1]["obs"]
                log.append((history[-p0:] if p0 else [],obs))
                if obs is not None:
                    y = np.eye(3)[obs]
                    gaps.append(np.mean((fc["CAL"]-y)**2-(fc["REG"]-y)**2))
                history.append(obs)

        feedback.extend(observer.finish(r))
        effects.extend(observer.effects)
        sensitivity.extend(observer.sensitivity)
        rng = random.Random(30000+s)
        init = rng.sample(range(3),3)
        seq = rng.sample(range(3),3)
        fixed = rng.choice(sorted(set(range(3))-{seq[0]}))
        repeat = (seq*4)[:10]
        demand = repeat+[fixed]*10+repeat if flow=="STR" else rng.choices(range(3),k=30)
        truth = np.zeros((37,5),dtype=int)
        returns = []
        for c,k in enumerate(init+demand,5):
            truth[c-1:,k] ^= 1
            if c>=8:
                returns.append((index[c,k],truth[c-1,k]))
        errors = np.array([a["errors"] for a in pred])
        current = np.take_along_axis(errors,truth[:,:,None],axis=2).squeeze(2)
        assert current.shape==(37,5)
        for i,cycle in enumerate(pred):
            timeline.append([s,flow,g,i+1,energy[i]/1000,seconds[i],current[i].mean(),
                             cycle["expert"],sum(a["steps"] for a in rows if a["c"]==i+1),
                             sum(a.get("alternative",{}).get("steps",0) for a in rows if a["c"]==i+1),
                             shares[i],grants[i],balance[i],cycle["budget"]["effective"],
                             cycle["budget"]["limit"],
                             sum(a["reserved"] for a in rows if a["c"]==i+1),cycle["mw"]/1000])
        sample,labels = [],[]
        for j in (3,4):
            for day in range(1,34):
                if j in present[day] and j not in present[day+1]:
                    assert j in present[day+4] and all(j not in present[day+h] for h in (1,2,3))
                    leave = index[day,j]
                    returned = index[day+4,j]
                    assert returned["gap"]
                    values_gap = [current[day-1,j],current[day+2,j],returned["after"][0],int(leave["reserved"])]
                    episodes.append([s,flow,g,j,day,day+4,leave["hazard"],*values_gap])
                    sample.append(values_gap)
                    labels.append(j)
        exit_mse,pre,post,covered = np.array(sample).T
        tests = r["exam"]
        assert len(tests)==96 and sorted((k,b) for k,b,*_ in tests)==[
            (k,b) for k in range(3) for b in range(2) for _ in range(16)]
        after = np.array([a["after"][b] for a,b in returns])
        brier = ((np.array([a["pred"] for a in pred[7:]])-np.eye(3)[demand])**2).mean(1)
        x = dict(joules=energy.sum()/1000,seconds=seconds.sum(),steps=sum(a["steps"] for a in rows),
                 quality=np.mean(after<=.05),global_mse=current[4:].mean(),
                 before=np.mean([a["before"][b] for a,b in returns]),after=after.mean(),
                 balanced=np.mean([a[-2] for a in tests]),outside=np.mean([a[-1] for a in tests]),
                                  suspended=pre.mean(),leaving=exit_mse.mean(),forget=(pre-exit_mse).mean(),
                 covered=covered.mean(),visits=len(rows),episodes=len(sample),
                 choices=len(observer.feedback)+len(observer.effects),completed=len(observer.history),
                 forced=sum(a.get("decision",[0])[0] for a in rows),
                 candidate=sum(a["candidate"] for a in rows),**extra,
                 brier=brier.mean(),switch=brier[[10,20]].mean(),
                 reg=np.mean([a["expert"]=="REG" for a in pred[7:]]),
                 control=sum(len(a["checks"])*64 for a in rows),extended=sum(a["extend"] for a in rows),
                 zero=sum(a["steps"]==0 for a in rows),peak_mib=r["peak"]/2**20)
        x.update(probe_steps=sum(a[26] for a in actions[-12:]),probe_j=sum(a[27] for a in actions[-12:]),
                 before34=current[27:33].mean(),from34=current[33:37].mean(),
                 first_a=current[7:17].mean(),middle_b=current[17:27].mean(),return_a=current[27:37].mean(),
                 recognized=int(18<=src["sleep"]<=27 and 28<=src["wake"]<=31),
                 awakened=int(bool(src["wake"])),changed_at_wake=sum(a[20] for a in actions[-12:] if a[3]==a[18]))
        x["alt_steps"] = sum(a.get("alternative",{}).get("steps",0) for a in rows)
        x["total_steps"] = x["steps"]+x["alt_steps"]
        x.update(tail=float(current[-5:].mean()),limited=sum(a["maximum"]<24 for a in rows),
                 exhausted=sum(a["maximum"]==0 for a in rows),early=current[4:32].mean(),start_mse=current[4:12].mean(),
                 hard_empty=sum(a["used_before"]==2240 for a in rows),
                 last_cost=pred[-1]["cost_after"],
                 branch_s=sum(z[9] for z in ledger[-37:]))
        plans = [u["plan"] for u in pred[1:]]
        for label,target,estimate,constant in [("steps","sample","demand",60),("j","observed_j","forecast_j",4)]:
            x["mae_"+label] = np.mean([abs(u[target]-u[estimate]) for u in plans])
            x["fixed_"+label] = np.mean([abs(u[target]-constant) for u in plans])
        x["forks"] = sum(e["fork"] for e in observer.effects)
        x["informative"] = sum(e.get("effect",0)!=0 for e in observer.effects)
        x["flips"] = sum(e.get("flip",0) for e in observer.effects)
        unexpected = [(a,b) for a,b in returns if pred[a["c"]-1]["pred"][a["k"]]<.5]
        debt = np.maximum(0,-balance[7:])
        x.update(debt=debt.mean(),peak_debt=debt.max(),abs_balance=abs(balance[7:]).mean(),
                 abs_cycle=abs(energy[7:]/1000-grants[7:]).mean(),
                 over=(energy[7:]/1000>grants[7:]).mean(),budget=grants.sum(),
                 met=float(balance[-1]>=0),residual=balance[-1],
                 reserved=sum(a["reserved"] for a in rows),
                 interruption=sum(a["reserved"] and a["gap"] for a in rows),
                 changed_limit=sum(a["budget"]["limit"]!=(6 if a["budget"]["share"]<low/full-.07
                                   else 1 if a["budget"]["share"]>low/full+.07 else 2) for a in pred),
                 unexpected=len(unexpected),unexpected_after=np.mean([a["after"][b] for a,b in unexpected]),
                 reentry_after=post.mean(),
                 modified=sum(abs(a["budget"]["effective"]-a["budget"]["share"])>1e-10 for a in pred))
        for level in (40,50,65):
            idx = np.array(shares)==level/100
            x[f"j{level}"] = energy[idx].mean()/1000
            x[f"steps{level}"] = sum(a["steps"] for a in rows if idx[a["c"]-1])/10
        for label in (3,4):
            task_episodes = np.array(labels)==label
            x[f"suspended{label}"] = pre[task_episodes].mean()
            x[f"forget{label}"] = (pre-exit_mse)[task_episodes].mean()
        assert np.isfinite(list(x.values())).all()
        values[trajectory] = x

if partial:
    print("Sequenze verificate",len(values))
    sys.exit(0)
assert len(values)==100,len(values)
assert len(timeline)==3700
for s in seeds:
    for flow in flows:
        gaps_by_method = [[(e[3],e[4]) for e in episodes if e[:3]==[s,flow,g]] for g in groups]
        assert all(gaps_by_method[0]==gaps for gaps in gaps_by_method)
assert len(set(tuple(a[:3]) for a in forecasts))==len(forecasts)

import csv
with open("cicli.csv","w",newline="") as out:
    writer = csv.writer(out,lineterminator="\n")
    writer.writerow(["seed","flow","group","cycle","joules","seconds","mse","expert","steps","alt_steps","share","grant","closing_balance","effective","pause_limit","reserved","power_w"])
    writer.writerows(timeline)

def table(file,fields,rows):
    with open(file,"w",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


assert len(actions)==1200
table("memoria.csv","seed flow group motif found sleep wake windows latency",memory_rows)
table("interventi.csv","seed flow group start time slack value p draw release u1 u2 u3 target prior prior_p found sleep wake dormant changed posterior saved delta gain audit probe_steps probe_j",actions)
table("bilancio.csv","seed flow group cycle used future future_j limited forks branch_s control_w sample_j prior_j updated_j demand sample forecast_j observed_j",ledger)
table("assenze.csv","seed flow group task exit_cycle return_cycle hazard exit_mse pre_mse post_mse reserved",episodes)
table("previsioni.csv","seed cycle task age hazard base absent",forecasts)
fields = ("seed flow group task decision end action n score price quota h uncertainty value cost "
          "UNC VOI available energy_left estimated_j used_before fork steps alt_steps auto_steps auto_mse full_mse effect observed flip")
table("rami.csv",fields,[[e.get(k,"") for k in fields.split()] for e in effects])
for (s,t,f,g),v in values.items():
    harm = max(0.,v["global_mse"]-values[s,t,f,"RESET-META"]["global_mse"])
    v.update(harm=harm,harmed=int(harm>0))
metrics = ("probe_steps probe_j before34 from34 first_a middle_b return_a recognized awakened changed_at_wake harm harmed steps alt_steps total_steps seconds joules watts idle_w net empty budget met "
           "suspended leaving forget reentry_after global_mse before balanced quality "
           "episodes choices completed forced forks informative flips peak_mib tail limited exhausted early start_mse hard_empty mae_steps fixed_steps mae_j fixed_j last_cost branch_s").split()
table("costi.csv","seed trial flow group "+" ".join(metrics),
      [[s,t,f,g]+[v[k] for k in metrics] for (s,t,f,g),v in values.items()])

by_seed = {(s,f,g):v for (s,t,f,g),v in values.items()}
assert len(by_seed)==100
report = {}
for part in ("STR","IID","ALL"):
    section = report[part] = {}
    for g in groups:
        arrays = {k:[float(np.mean([by_seed[s,f,g][k] for f in flows if part in (f,"ALL")]))
                     for s in seeds] for k in metrics}
        averages = {k:float(np.mean(v)) for k,v in arrays.items()}
        section[g] = dict(mean=averages,paired=arrays)
        print(part,g,*(f"{k}={averages[k]:.6f}" for k in ("suspended","alt_steps","total_steps","joules")))


def contrast(a,b):
    diff = a-b
    flips = np.array(list(product([-1,1],repeat=10)))
    null = np.abs((flips*diff).sum(1))
    limits = np.quantile(diff[draws].mean(1),[.025,.975])
    return dict(delta=float(diff.mean()),bounds=limits.tolist(),
                fraction=float(a.mean()/b.mean()-1) if b.mean() else None,
                wins=int(sum(diff<0)),p=float(np.mean(null>=abs(diff.sum())-1e-13)))


draws = np.random.default_rng(202634).integers(0,10,(10000,10))
pairs = report["comparisons"] = {}
for g,h in [(g,h) for i,g in enumerate(groups) for h in groups[:i]]:
    pairs[g+"-"+h] = {}
    for k in ("harm","harmed","suspended","global_mse","steps","alt_steps","total_steps","seconds",
              "joules","net","forget","balanced","reentry_after","leaving","forks","tail","limited","exhausted","early","start_mse"):
        a,b = (np.array(report["ALL"][m]["paired"][k]) for m in (g,h))
        # RESET-META definisce lo zero del danno. I segni verso lo zero strutturale
        # non sono scambiabili, quindi non riportare un p per quel confronto.
        if "RESET-META" in (g,h) and k in ("harm","harmed"):
            continue
        pairs[g+"-"+h][k] = contrast(a,b)
main = pairs["CAUSAL-RETURN-META-RESET-META"]
report["return_vs_reset"] = {
    g:contrast(np.array(report["STR"][g]["paired"]["return_a"]),
               np.array(report["STR"]["RESET-META"]["paired"]["return_a"]))
    for g in groups if g!="RESET-META"}
# Secondario esplorativo: ultima apertura utile e sei cicli precedenti.
report["last_window"] = {field:contrast(*(np.array(report["STR"][g]["paired"][field])
    for g in ("CAUSAL-RETURN-META","RESET-META"))) for field in ("before34","from34")}
test = report["return_vs_reset"]["CAUSAL-RETURN-META"]
criteria = dict(reduction=test["fraction"]<=-.02,exact=test["p"]<=.05,
                recognized=sum(report["STR"]["CAUSAL-RETURN-META"]["paired"]["recognized"])>=8,
                false_alarms=sum(report["IID"]["CAUSAL-RETURN-META"]["paired"]["awakened"])<=1,
                global_limit=main["global_mse"]["delta"]<=.0002,
                energy=main["joules"]["fraction"]<=.05,
                cap=all(v["total_steps"]<=2240 and v["probe_steps"]<=2880 for v in values.values()))
report["primary"] = dict(criteria=criteria,passed=all(criteria.values()))
print(report["primary"])


def counts(records):
    done = [e for e in records if "effect" in e]
    return dict(decisions=len(records),forks=sum(e["fork"] for e in records),
                skipped=sum(1-e["fork"] for e in records),completed=len(done),
                informative=sum(e["effect"]!=0 for e in done),
                flips=sum(e["flip"] for e in done),different_steps=sum(e["auto_steps"]!=24 for e in done),
                alt_steps=sum(e["alt_steps"] for e in records),
                reserves=sum(e["action"] for e in records),
                better_full=sum(e["effect"]>0 for e in done),
                better_auto=sum(e["effect"]<0 for e in done))


methods = groups
report["local"] = {g:counts([e for e in effects if e["group"]==g]) for g in methods}
# Diagnostica descrittiva. Classi disgiunte anche quando falliscono entrambi i vincoli.
report["gates"] = {}
for g in methods:
    stats = dict(low_value=0,steps_only=0,energy_only=0,both=0,opened=0)
    for e in effects:
        if e["group"]!=g:
            continue
        steps = e["available"]<48
        power = e["energy_left"] is not None and e["energy_left"]<e["estimated_j"]
        label = ("low_value" if not e["VOI"] else "both" if steps and power else
                 "steps_only" if steps else "energy_only" if power else "opened")
        stats[label] += 1
        assert e["fork"]==int(label=="opened")
    assert sum(stats.values())==report["local"][g]["decisions"]
    report["gates"][g] = stats
# Effetto di assegnazione a parita di storia, prima media entro seme.
report["interventions"] = {}
draw_index = {}
for g in groups:
    rows = [a for a in actions if a[2]==g]
    assert len(rows)==240
    for a in rows:
        key = (a[0],a[1],a[3])
        assert draw_index.setdefault(key,a[8])==a[8]
    profile = report["interventions"][g] = dict(released=sum(a[9] for a in rows))
    profile.update(suspensions=sum(a[17]==a[3] for a in rows),
                   reactivations=sum(a[18]==a[3] for a in rows),
                   dormant_windows=sum(a[19] for a in rows),
                   changed_on_wake=sum(a[20] for a in rows if a[18]==a[3]))
    probes = [a for a in rows if a[26]]
    profile.update(candidates=sum(a[22] is not None for a in rows),tested=len(probes),
                   accepted=sum(a[24]>0 for a in probes),confirmed=sum(a[24]>0 and a[25]>0 for a in probes),
                   concordant=sum(a[24]*a[25]>0 for a in probes))
    for i,name in enumerate(("first","second","third","window")):
        paired = []
        for seed in seeds:
            estimates = [a[13] if i==3 else a[10+i]/(a[7] if a[9] else a[7]-1)
                         for a in rows if a[0]==seed]
            assert len(estimates)==24
            paired.append(float(np.mean(estimates)))
        bounds = np.quantile(np.array(paired)[draws].mean(1),[.025,.975])
        profile[name] = dict(mean=float(np.mean(paired)),paired=paired,bounds=bounds.tolist())
    for baseline in ("RETURN-META","RESET-META","EARLY-RETURN-META"):
        ref_actions = {(a[0],a[1],a[3]):a[9] for a in actions if a[2]==baseline}
        profile["different_"+baseline] = sum(a[9]!=ref_actions[a[0],a[1],a[3]] for a in rows)
# Analisi di sensibilita preregistrata. Nessuna esclusione nel test principale.
sensitivity = report["leave_one_seed_out"] = {}
for g in groups:
    if g=="RESET-META":
        continue
    sensitivity[g] = {}
    for key in ("joules","global_mse","tail","suspended","harm"):
        a,b = (np.array(report["ALL"][m]["paired"][key]) for m in (g,"RESET-META"))
        sensitivity[g][key] = {str(seed):(float(np.delete(a,i).mean()/np.delete(b,i).mean()-1) if np.delete(b,i).mean() else None)
                               for i,seed in enumerate(seeds)}
report["branch_estimate_j"] = unit
report["omit_return"] = {}
for i,seed in enumerate(seeds):
    a,b = (np.delete(report["STR"][g]["paired"]["return_a"],i) for g in ("CAUSAL-RETURN-META","RESET-META"))
    report["omit_return"][str(seed)] = float(a.mean()/b.mean()-1)
# Confronto descrittivo di due meta della raccolta.
report["block_halves"] = {}
for offset,label in [(0,"01-10"),(10,"11-20")]:
    part = report["block_halves"][label] = {}
    for g in groups:
        rows = [by_seed[s,f,g] for s,f in pairs_order[offset:offset+10]]
        part[g] = {k:float(np.mean([a[k] for a in rows])) for k in ("joules","seconds","idle_w","global_mse")}
report["diagnostics"] = {}
for g in groups:
    j = [a["joules"] for key,a in values.items() if key[-1]==g]
    samples = [v[-1] for v in timeline if v[2]==g]
    report["diagnostics"][g] = dict(median_j=float(np.median(j)),above250=sum(int(v>250) for v in j),
                                    median_w=float(np.median(samples)),max_w=max(samples))
powers = [w for block in idle for _,w in power_bounds(block)]
report["energy"] = dict(idle_w=[min(powers),float(np.median(powers)),max(powers)],
    zero_cycles=sum(a["empty"] for a in values.values()),
    negatives=sum(a["net"]<0 for a in values.values()),
    total=sum(a["joules"] for a in values.values()),
    corr=float(np.corrcoef([[a[k] for a in values.values()] for k in ("seconds","joules")])[0,1]))
Path("risultati.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",newline="\n")
