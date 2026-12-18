"""Ricostruzione dai registri con Python e NumPy, o nuova campagna hardware."""
import argparse
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

src = Path(__file__).resolve().parent


def compress():
    with open("sequenze.jsonl","rb") as f,open("sequenze.jsonl.gz","xb") as raw:
        with gzip.GzipFile(filename="",fileobj=raw,mode="wb",mtime=0,compresslevel=6) as out:
            shutil.copyfileobj(f,out)


def check(folder):
    results = json.loads((folder/"risultati.json").read_text())["ALL"]
    advice = json.loads((folder/"cpm24.json").read_text())
    assert advice["digest"]==json.loads((folder/"hardware.json").read_text())["cpm_sha256"]
    for g,item in results.items():
        p = item["mean"]
        a = advice["advice"][g]["ranking"][0]
        assert a["expected_s"]==p["seconds"] and a["estimated_j"]==p["joules"]
        assert abs(a["score"]-p["quality"]/(1+p["seconds"]/30+p["joules"]/3000))<1e-10
    assert advice["direct"]==max(results,key=lambda g:advice["advice"][g]["ranking"][0]["score"])
    runs = json.loads((folder/"cpu.json").read_text())["runs"]
    assert len(runs)==5 and {a["group"] for a in runs}==set(results)
    for r in runs:
        assert r["seconds"]>0 and r["steps"]==json.loads((folder/"risultati.json").read_text())["STR"][r["group"]]["paired"]["steps"][0]


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Avviare senza -O")
    parser = argparse.ArgumentParser()
    parser.add_argument("--cpm",type=Path,help="Nuova raccolta usando la directory CPM01")
    parser.add_argument("--local",action="store_true",help="Nuova raccolta con formula locale a nodo singolo")
    args = parser.parse_args()
    out = Path(tempfile.mkdtemp(prefix="WSNE24-"))
    print(out,flush=True)

    def run(script,*params):
        subprocess.run([sys.executable,src/script,*params],cwd=out,check=True)

    fresh = args.local or args.cpm is not None
    params = [args.cpm.resolve()] if args.cpm else []
    if fresh:
        run("esperimento24.py",*params)
        import os
        os.chdir(out)
        compress()
        run("cpu24.py")
    else:
        for name in ("sequenze.jsonl.gz","hardware.json","fondo.jsonl","cpu.json","cpm24.json"):
            shutil.copyfile(src/name,out/name)
    run("analisi.py")
    run("grafico.py")
    run("controlli.py")
    if fresh:
        run("consultazione.py",*params)
    else:
        for name in ("risultati.json","cicli.csv","costi.csv","assenze.csv","previsioni.csv","feedback.csv","costi.svg"):
            if (src/name).read_bytes()!=(out/name).read_bytes():
                raise ValueError(f"Risultati diversi in {name}")
        print("Replica identica.")
    check(out)
    print("Controllo dei profili e del confronto CPU superato.")
