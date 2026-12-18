"""Verifica dei dati storici citati nella revisione, solo libreria standard."""
import csv
from pathlib import Path
from statistics import median,correlation

root = Path(__file__).resolve().parent.parent
with (root/"SPEACE-WSNE-22"/"cicli.csv").open(newline="") as src:
    rows = list(csv.DictReader(src))
sequences = {}
for r in rows:
    key = (r["seed"],r["flow"],r["group"])
    seq = sequences.setdefault(key,[])
    seq.append((float(r["seconds"]),float(r["joules"])))
assert len(rows)==2220 and len(sequences)==60
assert all(len(a)==37 for a in sequences.values())
print("Cicli a zero joule",sum(float(a["joules"])==0 for a in rows))
print("Mediana secondi",median(float(a["seconds"]) for a in rows))
totals = {key:tuple(map(sum,zip(*values))) for key,values in sequences.items()}
for method in sorted({k[-1] for k in totals}):
    elapsed,joules = map(sum,zip(*(v for k,v in totals.items() if k[-1]==method)))
    print(method,round(joules/elapsed,4),"W")
print("Correlazione tempo/energia sulle sequenze",correlation(*zip(*totals.values())))
print("Fasi che caricano il modello Theta")
for src in root.glob("SPEACE-WSNE-*/*.py"):
    if src.name!=Path(__file__).name and "WeightSpacePipeline.from_pretrained" in src.read_text(encoding="utf-8-sig"):
        print(src.relative_to(root))
