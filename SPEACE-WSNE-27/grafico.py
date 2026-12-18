"""Risultati osservati e copertura a parità di contesto."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

report = json.loads(Path("risultati.json").read_bytes())
data = report["ALL"]
ink,muted,teal,orange,slate = "#0e2d45","#465e72","#006c66","#ad491b","#426785"
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="860",viewBox="0 0 1120 860")
ET.SubElement(svg,"title").text = "Lavoro complessivo e precisione finale"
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


text(44,55,"Che cosa accade quando si esaurisce il budget?",32,ink,700)
text(44,91,"Medie su 20 sequenze per metodo. La MSE misura l’errore prima di riattivare le competenze sospese.",18,muted)
for x,title in [(44,"Metodo"),(173,"MSE"),(323,"Passi sul ramo scartato"),(760,"Passi totali"),(940,"J GPU lordi")]:
    text(x,146,title,17,ink,700)
scale = 280/max(v["mean"]["alt_steps"] for v in data.values())
for i,g in enumerate(["STEP","UNC","VOI","CAP","HOME-VOI"]):
    m = data[g]["mean"]
    y = 187+44*i
    col = teal if g=="HOME-VOI" else orange if g=="CAP" else slate
    text(44,y+5,g,17,col,700)
    text(252,y+5,number(m["suspended"],6),17,ink,600,"end")
    line(323,y,323+scale*m["alt_steps"],y,col,16)
    text(678,y+5,number(m["alt_steps"]),17,col,600,"end")
    text(850,y+5,number(m["total_steps"]),17,ink,500,"end")
    text(1036,y+5,number(m["joules"],2),17,ink,500,"end")
    line(44,y+21,1065,y+21)
text(44,448,"Errore nei cinque cicli finali",23,ink,700)
text(44,482,"MSE media sulle cinque funzioni ai cicli 33–37. Un valore inferiore indica maggiore precisione.",17,muted)
text(44,527,"Metodo",16,ink,700)
text(226,527,"MSE finale",16,ink,700)
text(779,527,"Visite senza passi disponibili¹",16,ink,700)
width = 370/max(x["mean"]["tail"] for x in data.values())
for i,g in enumerate(["STEP","UNC","VOI","CAP","HOME-VOI"]):
    m = data[g]["mean"]
    y = 562+42*i
    col = teal if g=="HOME-VOI" else orange if g=="CAP" else slate
    text(44,y+5,g,17,col,700)
    line(226,y,226+width*m["tail"],y,col,14)
    text(705,y+5,number(m["tail"],6),17,col,600,"end")
    text(975,y+5,number(m["exhausted"]),17,ink,600,"end")
text(44,789,"¹ Media per sequenza delle visite con budget residuo nullo per effetto del tetto, lungo tutti i 37 cicli.",16,muted)
text(44,820,"CAP e HOME-VOI possono spendere al massimo 2.240 passi Adam tra rete attiva e alternative.",16,muted)
ET.indent(svg)
Path("costi.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")
