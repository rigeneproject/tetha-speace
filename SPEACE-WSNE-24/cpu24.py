"""Confronto temporale a passi e ammissioni ai controlli fissati dal registro GPU."""
import gzip
import json
from pathlib import Path
import platform
import torch
from esperimento24 import run,GROUPS


def measure():
    with gzip.open("sequenze.jsonl.gz","rt") as src:
        block = [r for r in map(json.loads,src) if r["seed"]==2701 and r["flow"]=="STR"]
    assert sorted(x["group"] for x in block)==sorted(GROUPS)
    run(2701,"STR",block[0]["group"],short=True,replay=block[0])
    rows = []
    for r in block:
        m = run(2701,"STR",r["group"],replay=r)
        assert len(m["rows"])==len(r["rows"])
        assert [a["steps"] for a in m["rows"]]==[a["steps"] for a in r["rows"]]
        seconds = m["cycles"][-1]["end"][1]-m["initial"][1]
        gpu_seconds = r["cycles"][-1]["end"][1]-r["initial"][1]
        rows.append(dict(group=r["group"],seed=r["seed"],flow=r["flow"],seconds=seconds,
                         gpu_seconds=gpu_seconds,steps=sum(a["steps"] for a in m["rows"]),
                         control_changes=sum(a["eligible"]!=b["eligible"] for a,b in zip(m["rows"],r["rows"]))))
        print(rows[-1],flush=True)
    data = dict(cpu=platform.processor(),threads=torch.get_num_threads(),torch=torch.__version__,runs=rows)
    Path("cpu.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n",newline="\n")


if __name__=="__main__":
    measure()
