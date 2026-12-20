"""Controllo supplementare della risoluzione NVML per la calibrazione breve."""
import json,sys
from pathlib import Path
import numpy as np
from analisi import read,SEEDS,dataset
from esperimento38 import hw,torch,Memory,risk_fit

if __name__=="__main__":
    torch.set_num_threads(1)
    assert torch.cuda.device_count()==1
    hw.init(sys.argv[1])
    try:
        # Il ramo EARLY ignora i pesi di Memory.
        net = Memory().cuda().eval()
        risk_fit(net,*dataset(4099,2)[:2])
        rows = {}
        for seed in SEEDS:
            d = read(seed,Path.cwd())
            assert hw.digest==d["hardware"]["cpm"]
            x,y = dataset(seed,2)[:2]
            reps = 64
            start = hw.stamp()
            for _ in range(reps):
                v,_,_ = risk_fit(net,x,y)
            end = hw.stamp()
            np.testing.assert_allclose(v,d["risk"]["weights"],atol=1e-10)
            rows[seed] = dict(start=start,end=end,reps=reps,weights=v.tolist())
        Path("controllo_nvml.json").write_text(json.dumps(rows,indent=2)+"\n",newline="\n")
        print("J medi per calibrazione",np.mean([(r["end"][0]-r["start"][0])/64000 for r in rows.values()]))
    finally:
        hw.checked(hw.nv.nvmlShutdown())
