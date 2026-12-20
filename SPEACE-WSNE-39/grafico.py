"""Esporta due mappe dei valori medi per episodio, senza dipendenze grafiche."""
from pathlib import Path
import json
from dati import GROUPS,SIZES


def render(folder):
    report = json.loads((folder/"risultati.json").read_bytes())
    data = {g:report["ALL"][g]["episodes"] for g in GROUPS}
    names = ["META-CONFIRM","AWARE","CACHED","INCREMENTAL","HOMEOSTATIC"]
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="826" viewBox="0 0 1000 826" role="img">',
             '<title>Prezzo memorizzato e costo cumulativo per episodio</title>',
             '<rect width="1000" height="826" fill="#ffffff"/>',
             '<g font-family="Arial, sans-serif" fill="#123044">']

    def label(x,y,msg,size=17,weight=400,anchor="start",color="#123044"):
        lines.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="{color}">{msg}</text>')

    label(32,38,"SPEACE-WSNE-39     /     Dieci traiettorie sulla RTX 3060 Laptop",16,700,color="#206b6e")
    for key,top,title,sub,base in [
        ("price",82,"Prezzo in memoria prima della valutazione",
         "Joule per lotto logico di 128 sequenze. AWARE misura il prezzo corrente.",(6,103,103)),
        ("cumulative",450,"Consumo operativo cumulativo",
         "Joule dall’inizio della traiettoria, comprese le profilazioni richieste.",(27,74,128))]:
        label(32,top,title,26,700)
        label(32,top+29,sub)
        maximum = max(r[key] for g in GROUPS for r in data[g] if key in r)
        for i,size in enumerate(SIZES):
            x = 278+124*i
            label(x,top+63,f"Ep. {i+1}",17,700,"middle")
            label(x,top+84,f"{size} righe",15,600,"middle","#a24b16" if size==64 else "#476072")
        for j,g in enumerate(GROUPS):
            y = top+95+43*j
            label(32,y+26,names[j],17,700)
            for i,r in enumerate(data[g]):
                x = 219+124*i
                v = r.get(key)
                t = 0 if v is None else v/maximum
                tone = "#f4f4f4" if v is None else "#"+"".join(f"{round(245+(b-245)*t):02x}" for b in base)
                lines.append(f'<rect x="{x}" y="{y}" width="118" height="39" rx="4" fill="{tone}"/>')
                msg = "—" if v is None else (f"{v:.2f}" if key=="price" else f"{v:.1f}").replace(".",",")
                label(x+59,y+26,msg,19,600,"middle","#ffffff" if t>.59 else "#0a2335")
    label(32,800,"Le celle più scure indicano valori maggiori in ciascun pannello. META-CONFIRM non usa un prezzo.",16)
    lines.append("</g></svg>")
    (folder/"andamento.svg").write_text("\n".join(lines)+"\n",encoding="utf8",newline="\n")


if __name__=="__main__":
    render(Path.cwd())
