"""Consulenza CPM01 locale e controllo supplementare della risoluzione NVML."""
import json,sys
from pathlib import Path
from esperimento35 import GROUPS, SEEDS, Memory, dataset, evaluate, hw, torch

if __name__=="__main__":
    report = json.loads(Path("risultati.json").read_bytes())
    hw.init(sys.argv[1])
    try:
        assert hw.cpm and hw.digest==report["hardware"]["cpm"]
        net = Memory().cuda().eval()
        long = {}
        for seed in SEEDS:
            batches = torch.from_numpy(dataset(seed)[0]).split(128)
            evaluate(net,batches,0,1)
            row = evaluate(net,batches,0,256)
            del row["p"]
            long[seed] = row
        Path("controllo_nvml.json").write_text(json.dumps(long,indent=2)+"\n",newline="\n")
        advice = {g:hw.propose("WSNE35-"+g,report["ALL"][g]["mean"]) for g in GROUPS}
        result = dict(digest=hw.digest,advice=advice,direct=max(GROUPS,key=lambda g:advice[g]["ranking"][0]["score"]))
        print(result["direct"])
        Path("cpm35.json").write_text(json.dumps(result,indent=2)+"\n",newline="\n")
    finally:
        hw.checked(hw.nv.nvmlShutdown())
