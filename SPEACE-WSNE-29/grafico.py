"""Risultati osservati e copertura a parità di contesto."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

report = json.loads(Path("risultati.json").read_bytes())
data = report["ALL"]
ink,muted,teal,orange,slate = "#0e2d45","#465e72","#006c66","#ad491b","#426785"
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="860",viewBox="0 0 1120 860")
ET.SubElement(svg,"title").text = "Lavoro complessivo e precisione globale"
ET.SubElement(svg,"rect",width="1120",height="860",fill="#f7fafc")


def text(x,y,value,size=16,color=ink,weight=400,anchor="start"):
    ET.SubElement(svg,"text",x=str(x),y=str(y),fill=color,**{
        "font-family":"Segoe UI, sans-serif","font-size":str(size),
        "font-weight":str(weight),"text-anchor":anchor}).text=value


def line(x,y,x1,y1,color="#cfdae2",width=1):
    ET.SubElement(svg,"line",x1=str(x),y1=str(y),x2=str(x1),y2=str(y1),
                  stroke=color,**{"stroke-width":str(width)})


def number(n,d=1):
    return f"{n:.{d}f}".replace(".",",")


text(44,55,"Quando conviene liberare la riserva?",32,ink,700)
text(44,91,"Medie su 20 sequenze per metodo. La MSE misura l’errore prima di riattivare le competenze sospese.",18,muted)
for x,title in [(44,"Metodo"),(173,"MSE"),(323,"Passi sul ramo scartato"),(760,"Passi totali"),(940,"J GPU lordi")]:
    text(x,146,title,17,ink,700)
scale = 280/max(v["mean"]["alt_steps"] for v in data.values())
for i,g in enumerate(["CAP","RESERVE","STEPS","ENERGY","META"]):
    m = data[g]["mean"]
    y = 187+44*i
    col = teal if g=="META" else orange if g=="RESERVE" else slate
    text(44,y+5,g,17,col,700)
    text(252,y+5,number(m["suspended"],6),17,ink,600,"end")
    line(323,y,323+scale*m["alt_steps"],y,col,16)
    text(678,y+5,number(m["alt_steps"]),17,col,600,"end")
    text(850,y+5,number(m["total_steps"]),17,ink,500,"end")
    text(1036,y+5,number(m["joules"],2),17,ink,500,"end")
    line(44,y+21,1065,y+21)
text(44,448,"Errore globale sotto il tetto di 2.240 passi",23,ink,700)
text(44,482,"MSE media sulle cinque funzioni ai cicli 5–37. Un valore inferiore indica maggiore precisione.",17,muted)
text(44,527,"Metodo",16,ink,700)
text(226,527,"MSE globale",16,ink,700)
text(779,527,"Visite senza passi disponibili¹",16,ink,700)
width = 370/max(x["mean"]["global_mse"] for x in data.values())
for i,g in enumerate(["CAP","RESERVE","STEPS","ENERGY","META"]):
    m = data[g]["mean"]
    y = 562+42*i
    col = teal if g=="META" else orange if g=="RESERVE" else slate
    text(44,y+5,g,17,col,700)
    line(226,y,226+width*m["global_mse"],y,col,14)
    text(705,y+5,number(m["global_mse"],6),17,col,600,"end")
    text(975,y+5,number(m["exhausted"]),17,ink,600,"end")
text(44,789,"¹ Media per sequenza delle visite con massimo locale nullo, lungo tutti i 37 cicli.",16,muted)
text(44,820,"Tutti i metodi possono spendere al massimo 2.240 passi Adam tra rete attiva e alternative.",16,muted)
ET.indent(svg)
Path("costi.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")

# Il grafico mostra gli effetti ponderati, senza dividere le finestre in campioni indipendenti.
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="550",viewBox="0 0 1120 550")
ET.SubElement(svg,"title").text = "Utilità di liberare la riserva nei tre cicli della finestra"
ET.SubElement(svg,"rect",width="1120",height="550",fill="#f7fafc")
text(44,55,"Quanto dura l’effetto di liberare risorse?",31,ink,700)
text(44,93,"META · 240 assegnazioni in 20 sequenze. Valori positivi favoriscono la riduzione della riserva.",18,muted)
text(44,147,"Periodo",17,ink,700)
text(302,147,"← Conservare",16,muted)
text(802,147,"Liberare →",16,muted,400,"end")
text(1068,147,"Δ utilità",17,ink,700,"end")
labels = ["1° ciclo · scelta","2° ciclo · conferma","3° ciclo · ripristino","Intera finestra"]
stats = [report["interventions"][k] for k in ("first","second","third","window")]
radius = max(abs(v) for row in stats for v in row["bounds"])
def project(value):
    return round(552+240*value/radius,3)

for i in range(-2,3):
    x = 552+120*i
    line(x,167,x,409,muted if not i else "#dce6ec",1.5 if not i else 1)
    text(x,435,number(i*radius/2,3),15,muted,400,"middle")
for i,(label,row) in enumerate(zip(labels,stats)):
    y = 199+i*58
    a,b = map(project,row["bounds"])
    color = teal if i==3 else slate
    text(44,y+6,label,18,color,700 if i==3 else 500)
    line(a,y,b,y,color,4)
    for x in (a,b):
        line(x,y-8,x,y+8,color,2)
    ET.SubElement(svg,"circle",cx=str(project(row["mean"])),cy=str(y),r="8",fill=color,stroke="white",**{"stroke-width":"2"})
    text(1068,y+6,number(row["mean"],5),18,color,700,"end")
text(44,483,"Punti e barre indicano la media ponderata per probabilità di assegnazione e l’intervallo bootstrap al 95%.",17,muted)
text(44,514,"Il ricampionamento mantiene insieme i due flussi di ogni seme. L’utilità combina errore di training, passi e joule.",17,muted)
ET.indent(svg)
Path("effetti.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")
