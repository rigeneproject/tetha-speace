"""Risultati osservati e copertura a parità di contesto."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

report = json.loads(Path("risultati.json").read_bytes())
data = report["ALL"]
ink,muted,teal,orange,slate = "#0e2d45","#465e72","#006c66","#ad491b","#426785"
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="664",viewBox="0 0 1120 664")
ET.SubElement(svg,"title").text = "Lavoro complessivo e precisione globale"
ET.SubElement(svg,"rect",width="1120",height="664",fill="#f7fafc")


def text(x,y,value,size=16,color=ink,weight=400,anchor="start"):
    ET.SubElement(svg,"text",x=str(x),y=str(y),fill=color,**{
        "font-family":"Segoe UI, sans-serif","font-size":str(size),
        "font-weight":str(weight),"text-anchor":anchor}).text=value


def line(x,y,x1,y1,color="#cfdae2",width=1):
    ET.SubElement(svg,"line",x1=str(x),y1=str(y),x2=str(x1),y2=str(y1),
                  stroke=color,**{"stroke-width":str(width)})


def number(n,d=1):
    return f"{n:.{d}f}".replace(".",",")


groups = ["RESERVE","RANDOM","META","PERSIST-META","TRANSFER-META"]
text(44,55,"Quanto cambia la precisione con la memoria?",31,ink,700)
text(44,90,"Errore medio sui cicli 5–37 per ambiente di destinazione. Valori più bassi indicano maggiore precisione.",18,muted)
for col,title in [(44,"Politica"),(248,"STR · strutturato"),(665,"IID · casuale")]:
    text(col,145,title,18,ink,700)
top = max(report[f][g]["mean"]["global_mse"] for f in ("STR","IID") for g in groups)
for i,g in enumerate(groups):
    y = 185+48*i
    color = teal if g=="META" else orange if g=="RANDOM" else slate
    text(44,y+6,g,17,color,700)
    for x,f in [(248,"STR"),(665,"IID")]:
        v = report[f][g]["mean"]["global_mse"]
        line(x,y,x+round(265*v/top,3),y,color,14)
        text(x+382,y+6,number(v,6),17,color,600,"end")
    line(44,y+25,1064,y+25)
text(44,451,"Energia lorda della GPU per sequenza",22,ink,700)
for i,g in enumerate(groups):
    x = 44+209*i
    text(x,497,g,16,ink,700)
    text(x,530,number(data[g]["mean"]["joules"],2)+" J",22,teal,700)
    text(x,557,"Mediana "+number(report["diagnostics"][g]["median_j"],2)+" J",15,muted)
text(44,614,"Ogni politica è valutata su 10 semi per regime. La misura NVML include l’attività di fondo dell’intera GPU.",17,muted)
ET.indent(svg)
Path("costi.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")

svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="609",viewBox="0 0 1120 609")
ET.SubElement(svg,"title").text = "Effetto di assegnazione nel corso dei tre cicli"
ET.SubElement(svg,"rect",width="1120",height="609",fill="#f7fafc")
text(44,55,"Effetto del rilascio sull’utilità a tre cicli",31,ink,700)
text(44,93,"240 finestre per politica. Le barre indicano gli intervalli bootstrap al 95% sui dieci semi appaiati.",18,muted)
for x,title in [(44,"Politica"),(281,"← Conservare"),(674,"Liberare →"),(880,"Δ utilità"),(989,"Rilasci")]:
    text(x,150,title,17,ink,700)
stats = report["interventions"]
radius = max(abs(v) for row in stats.values() for v in row["window"]["bounds"])
def project(value):
    return round(525+244*value/radius,3)

for i in range(-2,3):
    x = 525+122*i
    line(x,167,x,409,muted if not i else "#dce6ec",1.5 if not i else 1)
    text(x,435,number(i*radius/2,3),15,muted,400,"middle")
for i,g in enumerate(groups[1:]):
    row = stats[g]["window"]
    y = 199+i*58
    a,b = map(project,row["bounds"])
    color = teal if g=="META" else orange if g=="RANDOM" else slate
    text(44,y+6,g,17,color,700)
    line(a,y,b,y,color,4)
    for x in (a,b):
        line(x,y-8,x,y+8,color,2)
    ET.SubElement(svg,"circle",cx=str(project(row["mean"])),cy=str(y),r="8",fill=color,stroke="white",**{"stroke-width":"2"})
    text(946,y+6,number(row["mean"],5),17,color,700,"end")
    text(1044,y+6,str(stats[g]["released"]),17,ink,600,"end")
text(44,491,"I punti stimano l’effetto dell’assegnazione randomizzata entro ciascuna politica, ponderato per probabilità inversa.",17,muted)
text(44,526,"Un effetto positivo favorisce il rilascio. L’utilità combina errore di addestramento, passi ed energia.",17,muted)
text(44,561,"RESERVE mantiene i tassi fissi. Il confronto principale tra META e RANDOM usa la MSE globale sui test.",17,muted)
ET.indent(svg)
Path("effetti.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")
