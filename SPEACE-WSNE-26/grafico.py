"""Risultati osservati e copertura a parità di contesto."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

report = json.loads(Path("risultati.json").read_bytes())
data = report["ALL"]
ink,muted,teal,orange,slate = "#0e2d45","#465e72","#006c66","#ad491b","#426785"
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="860",viewBox="0 0 1120 860")
ET.SubElement(svg,"title").text = "Costo delle alternative e copertura delle informazioni utili"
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


text(44,55,"Quando conviene simulare l’alternativa?",32,ink,700)
text(44,91,"Medie su 20 sequenze per metodo. La MSE misura l’errore prima di riattivare le competenze sospese.",18,muted)
for x,title in [(44,"Metodo"),(173,"MSE"),(323,"Passi sul ramo scartato"),(760,"Passi totali"),(940,"J GPU lordi")]:
    text(x,146,title,17,ink,700)
scale = 280/max(v["mean"]["alt_steps"] for v in data.values())
for i,g in enumerate(["STEP","HIST","CF","UNC","VOI"]):
    m = data[g]["mean"]
    y = 187+44*i
    col = teal if g=="VOI" else orange if g=="UNC" else slate
    text(44,y+5,g,17,col,700)
    text(252,y+5,number(m["suspended"],6),17,ink,600,"end")
    line(323,y,323+scale*m["alt_steps"],y,col,16)
    text(678,y+5,number(m["alt_steps"]),17,col,600,"end")
    text(850,y+5,number(m["total_steps"]),17,ink,500,"end")
    text(1036,y+5,number(m["joules"],2),17,ink,500,"end")
    line(44,y+21,1065,y+21)
text(44,448,"Quali esiti avrebbero intercettato i due filtri?",23,ink,700)
text(44,482,"Stessa storia di CF. Ogni frazione indica quanti casi il filtro seleziona sul totale di quella categoria.",17,muted)
on = report["on_cf"]
for x,label,col in [(350,"UNC · incertezza",orange),(720,"VOI · valore atteso",teal)]:
    text(x,531,label,17,col,700)
for i,(field,label) in enumerate([("decisions","Decisioni"),("completed","Esiti disponibili"),
                                 ("informative","Benefici diversi da zero"),("flips","Cambi di azione¹")]):
    y = 571+49*i
    text(44,y+5,label,17,ink,500)
    total = on["CF"][field]
    for x,g,col in [(350,"UNC",orange),(720,"VOI",teal)]:
        n = on[g][field]
        line(x,y,x+211,y,"#dbe5ed",15)
        if total:
            line(x,y,x+211*n/total,y,col,15)
        text(x+236,y+5,f"{n} / {total}",16,col,600)
text(44,782,"¹ L’esito, da solo, sposta la scelta oltre la soglia quando si rivaluta il contesto originale.",16,muted)
text(44,814,"La copertura descrive i dati raccolti da CF. Le strategie selettive seguono traiettorie proprie.",16,muted)
ET.indent(svg)
Path("costi.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")
