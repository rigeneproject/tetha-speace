"""Smoke test separato. Passare il percorso di fla/ops/parattt/naive.py."""
import hashlib
import json
from pathlib import Path
import runpy
import sys
import torch

src = Path(sys.argv[1])
data = src.read_bytes()
if hashlib.sha256(data).hexdigest() != "340eff67a9f33a470d306904c729af12fa3235ad8e6fe2353ea60a2c1500285e":
    raise ValueError("Versione inattesa. Usare il blob cce9a85885a7f3dae43c78bff960337b194cd34c con terminatori LF.")
ops = runpy.run_path(str(src))
exact = ops["naive_recurrent_parattt"]
picard = ops["naive_picard_parattt"]
device = sys.argv[2] if len(sys.argv)>2 else "cpu"
torch.set_num_threads(1)
if device=="cuda":
    torch.cuda.reset_peak_memory_stats()

with torch.no_grad():
    torch.manual_seed(34)
    def vector():
        return torch.randn(10,37,2,16)
    q,k = [torch.nn.functional.normalize(vector(),dim=-1) for _ in range(2)]
    v = vector()
    params = [x.to(device) for x in (q,k,v,*[torch.full((10,37,2),x) for x in (-.03,.3,.2)])]
    weights = dict(W1=torch.randn(2,16,16).to(device)/4,W2=torch.randn(2,16,16).to(device)/4)
    ref,state = exact(*params,**weights,output_final_state=True)
    first,cache = exact(*(x[:,:21] for x in params),**weights,output_final_state=True)
    saved = tuple(x.clone() for x in cache)
    second,end = exact(*(x[:,21:] for x in params),**weights,initial_state=saved,output_final_state=True)
    joined = torch.cat([first,second],1)
    torch.testing.assert_close(joined,ref)
    for x,y in zip(state,end):
        torch.testing.assert_close(x,y)
    errors = {}
    for n in (0,1,2,4,8):
        out,_ = picard(*params,**weights,num_iters=n)
        errors[n] = float((out-ref).norm()/ref.norm())
    print(json.dumps(dict(torch=torch.__version__,device=device,cache_bytes=sum(x.nbytes for x in saved),
                          max_split_error=float((joined-ref).abs().max()),relative_l2=errors,
                          peak_allocated=torch.cuda.max_memory_allocated() if device=="cuda" else None),indent=2))
