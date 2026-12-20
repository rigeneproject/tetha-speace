"""Risultati osservati e copertura a parità di contesto."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

report = json.loads(Path("risultati.json").read_bytes())
data = report["ALL"]
ink,muted,teal,orange,slate = "#0e2d45","#465e72","#006c66","#ad491b","#426785"
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="664",viewBox="0 0 1120 664")
ET.SubElement(svg,"title").text = "Errore nel tratto finale e consumi GPU"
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


groups = ["RESET-META","TIMER-META","RETURN-META","EARLY-RETURN-META","CAUSAL-RETURN-META"]
text(44,55,"Quanto errore resta nei cicli 28–37?",31,ink,700)
text(44,90,"MSE sulle cinque funzioni al ritorno di A in STR e nello stesso intervallo del controllo casuale IID.",18,muted)
for col,title in [(44,"Politica"),(248,"STR · strutturato"),(665,"IID · casuale")]:
    text(col,145,title,18,ink,700)
top = max(report[f][g]["mean"]["return_a"] for f in ("STR","IID") for g in groups) or 1.
for i,g in enumerate(groups):
    y = 185+48*i
    color = teal if g=="CAUSAL-RETURN-META" else orange if g=="RESET-META" else slate
    text(44,y+6,g,14,color,700)
    for x,f in [(248,"STR"),(665,"IID")]:
        v = report[f][g]["mean"]["return_a"]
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
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="708",viewBox="0 0 1120 708")
ET.SubElement(svg,"title").text = "Memoria dormiente e riattivazione in STR"
ET.SubElement(svg,"rect",width="1120",height="708",fill="#f7fafc")
text(44,55,"Quando si riattiva la memoria in CAUSAL-RETURN-META?",30,ink,700)
text(44,90,"Ogni colonna indica il primo ciclo di una finestra. Lo stato dipende solo dai segnali già osservati.",18,muted)
with open("interventi.csv",newline="") as src:
    rows = {(int(a["seed"]),int(a["start"])):a for a in csv.DictReader(src)
            if a["flow"]=="STR" and a["group"]=="CAUSAL-RETURN-META"}
text(44,171,"Seme",17,ink,700)
for j in range(12):
    c = 3*j+1
    x = 172+78*j
    text(x,134,"Avvio" if c<8 else "A" if c<18 else "B" if c<28 else "Ritorno",14,muted,600,"middle")
    text(x,171,str(c),17,ink,700,"middle")
for i,seed in enumerate(range(3701,3711)):
    y = 189+39*i
    text(44,y+23,str(seed),16,ink,700)
    for j in range(12):
        c = 3*j+1
        a = rows[seed,c]
        color,label = ("#e0e9ef","·")
        if int(a["wake"]):
            color,label = teal,"R*" if int(a["changed"]) else "R"
        elif a["gain"]:
            color,label = "#713b63","G-" if float(a["gain"])<0 else "G0"
        elif int(a["dormant"]):
            color,label = orange,"D"
        elif int(a["found"]):
            color,label = slate,"A"
        ET.SubElement(svg,"rect",x=str(137+78*j),y=str(y),width="70",height="35",rx="4",fill=color)
        text(172+78*j,y+23,label,16,ink if label=="·" else "#ffffff",600,"middle")
text(44,616,"·   In attesa",16,muted,700)
text(230,616,"A   Motivo riconosciuto",16,slate,700)
text(510,616,"D   Memoria dormiente",16,orange,700)
text(810,616,"R   Memoria riattivata",16,teal,700)
text(44,662,"G0   Nessun contrasto utile             G-   Guadagno negativo             R*   Recupero con cambio di azione",17,muted)
ET.indent(svg)
Path("effetti.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")
