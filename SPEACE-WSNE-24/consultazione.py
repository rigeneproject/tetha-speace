"""Consultazione a posteriori per un unico nodo locale. Nessun invio remoto."""
from pathlib import Path
import json
import sys
import runtime24 as hw
from esperimento24 import GROUPS


def consult(path):
    hw.init(path)
    try:
        data = json.loads(Path("risultati.json").read_text())["ALL"]
        proposals = {g:hw.propose("WSNE24-"+g,data[g]["mean"]) for g in GROUPS}
        return dict(digest=hw.digest if path else None,advice=proposals,
                    direct=max(GROUPS,key=lambda g:proposals[g]["ranking"][0]["score"]))
    finally:
        hw.checked(hw.nv.nvmlShutdown())


if __name__=="__main__":
    result = consult(sys.argv[1] if len(sys.argv)>1 else None)
    print(result["direct"])
    Path("cpm24.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",newline="\n")
