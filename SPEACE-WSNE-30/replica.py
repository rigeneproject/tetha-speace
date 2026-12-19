"""Replica offline in directory temporanea, oppure nuova campagna con --cpm."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

src = Path(__file__).resolve().parent


def check(out):
    data = json.loads((out/"risultati.json").read_bytes())["ALL"]
    cpm = json.loads((out/"cpm30.json").read_bytes())
    hw = json.loads((out/"hardware.json").read_bytes())
    assert cpm["digest"]==hw["cpm_sha256"]=="f4b531cb4856ea28e54816b6a334fe87389547f8e509fd019c0417a5ac856238"
    assert hw["protocol"]=="102a7686518fb72c10737c2709ded117acda808f"
    scores = {}
    for g,result in data.items():
        a = cpm["advice"][g]
        assert a["status"]=="PROPOSAL" and a["mode"]=="adaptive"
        row = a["ranking"][0]
        m = result["mean"]
        assert row["quality"]==m["quality"] and row["estimated_j"]==m["joules"]
        assert row["expected_s"]==m["seconds"]
        scores[g] = m["quality"]/(1+m["seconds"]/30+m["joules"]/3000)
        assert abs(row["score"]-scores[g])<1e-10
    assert cpm["direct"]==max(scores,key=scores.get)


def main():
    if not __debug__:
        raise RuntimeError("Avviare senza -O")
    parser = argparse.ArgumentParser()
    parser.add_argument("--cpm",type=Path,help="Directory CPM01 per una nuova raccolta GPU")
    args = parser.parse_args()
    out = Path(tempfile.mkdtemp(prefix="WSNE30-"))
    print(out,flush=True)

    def run(script,*params):
        subprocess.run([sys.executable,src/script,*params],cwd=out,check=True)

    if args.cpm:
        run("esperimento30.py",args.cpm.resolve())
    else:
        shutil.copytree(src/"blocchi",out/"blocchi")
        for name in ("hardware.json","cpm30.json"):
            shutil.copyfile(src/name,out/name)
    run("analisi.py")
    run("controlli.py")
    run("grafico.py")
    if args.cpm:
        run("consultazione.py",args.cpm.resolve())
    else:
        for name in ("risultati.json","cicli.csv","rami.csv","assenze.csv",
                     "bilancio.csv","memoria.csv","interventi.csv","previsioni.csv","costi.csv","costi.svg","effetti.svg"):
            if (src/name).read_bytes()!=(out/name).read_bytes():
                raise ValueError(f"Risultati diversi in {name}")
        print("Replica identica.")
    check(out)
    print("Controllo dei profili CPM01 superato.")


if __name__=="__main__":
    main()
