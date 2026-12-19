"""Risultati osservati e copertura a parità di contesto."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

report = json.loads(Path("risultati.json").read_bytes())
data = report["ALL"]
ink,muted,teal,orange,slate = "#0e2d45","#465e72","#006c66","#ad491b","#426785"
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="664",viewBox="0 0 1120 664")
ET.SubElement(svg,"title").text = "Danno rispetto a RANDOM e consumi GPU"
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


groups = ["RANDOM","TRANSFER-META","WEIGHTED-TRANSFER","GATED-TRANSFER","AUTONOMOUS-META"]
text(44,55,"Quanto errore si aggiunge rispetto a RANDOM?",31,ink,700)
text(44,90,"Solo le perdite di precisione contribuiscono al danno medio. Un valore più basso è preferibile.",18,muted)
for col,title in [(44,"Politica"),(248,"STR · strutturato"),(665,"IID · casuale")]:
    text(col,145,title,18,ink,700)
top = max(report[f][g]["mean"]["harm"] for f in ("STR","IID") for g in groups) or 1.
for i,g in enumerate(groups):
    y = 185+48*i
    color = teal if g=="AUTONOMOUS-META" else orange if g=="TRANSFER-META" else slate
    text(44,y+6,g,15,color,700)
    for x,f in [(248,"STR"),(665,"IID")]:
        v = report[f][g]["mean"]["harm"]
        line(x,y,x+round(265*v/top,3),y,color,14)
        text(x+382,y+6,number(v,6),17,color,600,"end")
    line(44,y+25,1064,y+25)
text(44,451,"Energia lorda della GPU per sequenza",22,ink,700)
for i,g in enumerate(groups):
    x = 44+209*i
    text(x,497,g,14,ink,700)
    text(x,530,number(data[g]["mean"]["joules"],2)+" J",22,teal,700)
    text(x,557,"Mediana "+number(report["diagnostics"][g]["median_j"],2)+" J",15,muted)
text(44,614,"Ogni politica è valutata su 10 semi per regime. La misura NVML include l’attività di fondo dell’intera GPU.",17,muted)
ET.indent(svg)
Path("costi.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")

import csv
from statistics import mean

svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="630",viewBox="0 0 1120 630")
ET.SubElement(svg,"title").text = "Contributo della memoria storica per finestra"
ET.SubElement(svg,"rect",width="1120",height="630",fill="#f7fafc")
text(44,55,"Quanto pesa la memoria durante l’apprendimento?",31,ink,700)
text(44,93,"Media su 20 sequenze per metodo. Il peso varia da zero, solo dati locali, a uno, archivio integrale.",18,muted)
with open("interventi.csv",newline="") as src:
    rows = list(csv.DictReader(src))
text(44,152,"Ciclo iniziale",17,ink,700)
for j in range(12):
    text(293+66*j,152,str(3*j+1),17,ink,700,"middle")
for i,g in enumerate(groups[1:]):
    y = 172+64*i
    text(44,y+32,g,16,ink,700)
    for j in range(12):
        v = mean(float(a["weight"]) for a in rows if a["group"]==g and int(a["start"])==3*j+1)
        fill = "#%02x%02x%02x"%tuple(round(a+(b-a)*v) for a,b in zip((229,240,245),(0,84,83)))
        x = 263+66*j
        ET.SubElement(svg,"rect",x=str(x),y=str(y),width="60",height="52",rx="4",fill=fill)
        text(x+30,y+32,number(v,2),16,"#ffffff" if v>=.56 else ink,600,"middle")
text(44,482,"Esclusioni definitive già attive all’inizio della finestra",20,ink,700)
text(44,526,"AUTONOMOUS-META",16,teal,700)
for j in range(12):
    n = sum(int(a["dropped"]) for a in rows if a["group"]=="AUTONOMOUS-META" and int(a["start"])==3*j+1)
    text(293+66*j,526,str(n),18,teal,700,"middle")
text(44,586,"Un peso nullo può essere temporaneo. Le esclusioni definitive restano attive fino alla fine della sequenza.",17,muted)
ET.indent(svg)
Path("effetti.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")
