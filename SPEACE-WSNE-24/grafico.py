"""Costi, conservazione ed energia delle sequenze WSNE-24."""
import csv
import json
from pathlib import Path
import xml.etree.ElementTree as ET

results = json.loads(Path("risultati.json").read_text())["ALL"]
with open("costi.csv",newline="") as src:
    rows = list(csv.DictReader(src))
ink = "#142d46"
muted = "#54687c"
colors = {"SEL":"#45607b","STEP":"#ad5718","DELAY":"#3f7798","HIST":"#75589d","META":"#007962"}
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="810",viewBox="0 0 1120 810")
ET.SubElement(svg,"title").text = "Conservazione, passi Adam e costi GPU di cento sequenze"
ET.SubElement(svg,"rect",width="1120",height="810",fill="#f7fafc")


def text(x,y,value,size=16,color=ink,weight=400,anchor="start"):
    ET.SubElement(svg,"text",x=str(x),y=str(y),fill=color,**{
        "font-family":"Segoe UI, sans-serif","font-size":str(size),
        "font-weight":str(weight),"text-anchor":anchor}).text=value


def line(x,y,x1,y1,color="#d8e2ea",width=1):
    ET.SubElement(svg,"line",x1=str(x),y1=str(y),x2=str(x1),y2=str(y1),
                  stroke=color,**{"stroke-width":str(width)})


def number(n,d=1):
    return f"{n:.{d}f}".replace(".",",")


text(43,54,"Imparare dagli esiti a distanza di tempo",31,ink,700)
text(43,90,"10 semi appaiati   /   2 ambienti   /   20 sequenze di 37 cicli per strategia",18,muted)
for x,title in [(143,"MSE prima del rientro"),(524,"Passi Adam"),(753,"Joule GPU lordi"),(945,"Joule netti¹")]:
    text(x,145,title,18,ink,700)
scale = 227/max(a["mean"]["suspended"] for a in results.values())
for i,(g,col) in enumerate(colors.items()):
    m = results[g]["mean"]
    y = 185+45*i
    text(43,y+5,g,17,col,700)
    end = 143+scale*m["suspended"]
    line(143,y,end,y,col,14)
    text(389,y+5,number(m["suspended"],5),16,col,600)
    for x,key in [(631,"steps"),(878,"joules"),(1048,"net")]:
        text(x,y+5,number(m[key]),17,ink,500,"end")
    line(43,y+22,1070,y+22)
text(43,430,"Quanto dell’energia lorda segue la durata?",21,ink,700)
text(43,461,"Ogni punto rappresenta un’intera sequenza. Colori come nella tabella.",16,muted)
sec = max(float(r["seconds"]) for r in rows)
joule = max(float(r["joules"]) for r in rows)
xmax = int(sec)+1
ymax = (int(joule/40)+1)*40
for i in range(6):
    y = 689-38*i
    line(113,y,1053,y)
    text(101,y+5,number(i*ymax/5,0),14,muted,anchor="end")
for i in range(xmax+1):
    x = 113+940*i/xmax
    text(x,713,str(i),14,muted,anchor="middle")
text(44,498,"J",15,ink,700)
text(1054,736,"Secondi",15,ink,600,"end")
for r in rows:
    ET.SubElement(svg,"circle",cx=f'{113+940*float(r["seconds"])/xmax:.2f}',
                  cy=f'{689-190*float(r["joules"])/ymax:.2f}',r="4.3",opacity=".74",fill=colors[r["group"]])
text(43,762,"¹ Stima che sottrae il fondo GPU interpolato tra le misure precedenti e successive a ogni blocco.",16,muted)
text(43,786,"Valori medi per sequenza. Il sensore riguarda la scheda intera. Una MSE minore indica migliore conservazione.",16,muted)
ET.indent(svg)
Path("costi.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")
