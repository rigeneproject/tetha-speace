"""Consulenza CPM01 locale."""
import json,sys
from pathlib import Path
from esperimento38 import GROUPS, hw

if __name__=="__main__":
    report = json.loads(Path("risultati.json").read_bytes())
    hw.init(sys.argv[1])
    try:
        assert hw.cpm and hw.digest==report["hardware"]["cpm"]
        advice = {g:hw.propose("WSNE38-"+g,report["ALL"][g]["mean"]) for g in GROUPS}
        result = dict(digest=hw.digest,advice=advice,direct=max(GROUPS,key=lambda g:advice[g]["ranking"][0]["score"]))
        print(result["direct"])
        Path("cpm38.json").write_text(json.dumps(result,indent=2)+"\n",newline="\n")
    finally:
        hw.checked(hw.nv.nvmlShutdown())
