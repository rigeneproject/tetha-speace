"""Esiti per destinazione e differenze individuali PERSIST meno CF."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

data = json.loads(Path("risultati.json").read_bytes())["target"]
ink,muted,teal,orange,slate = "#0e2d45","#465e72","#006c66","#ad491b","#426785"
svg = ET.Element("svg",xmlns="http://www.w3.org/2000/svg",width="1120",height="846",viewBox="0 0 1120 846")
ET.SubElement(svg,"title").text = "Conservazione, costo delle biforcazioni e trasferimento per coppia"
ET.SubElement(svg,"rect",width="1120",height="846",fill="#f7fafc")


def text(x,y,value,size=16,color=ink,weight=400,anchor="start"):
    ET.SubElement(svg,"text",x=str(x),y=str(y),fill=color,**{
        "font-family":"Segoe UI, sans-serif","font-size":str(size),
        "font-weight":str(weight),"text-anchor":anchor}).text=value


def line(x,y,x1,y1,color="#cfdae2",width=1):
    ET.SubElement(svg,"line",x1=str(x),y1=str(y),x2=str(x1),y2=str(y1),
                  stroke=color,**{"stroke-width":str(width)})


def number(n,d=1):
    return f"{n:.{d}f}".replace(".",",")


text(44,55,"Quanto aiuta l’esperienza precedente?",32,ink,700)
text(44,91,"Medie sulle 10 sequenze di destinazione per strategia. Un errore minore indica migliore conservazione.",18,muted)
for x,title in [(44,"Strategia"),(191,"MSE al rientro¹"),(389,"Passi Adam"),(802,"Totale"),(932,"J GPU lordi")]:
    text(x,146,title,17,ink,700)
scale = 362/max(v["mean"]["total_steps"] for v in data.values())
for i,g in enumerate(["STEP","HIST","META","CF","PERSIST"]):
    m = data[g]["mean"]
    y = 187+44*i
    text(44,y+5,g,17,ink,700)
    text(305,y+5,number(m["suspended"],6),17,ink,600,"end")
    mid,end = 389+scale*m["steps"],389+scale*m["total_steps"]
    line(389,y,mid,y,slate,16)
    line(mid,y,end,y,orange,16)
    text(859,y+5,number(m["total_steps"]),17,ink,500,"end")
    text(1029,y+5,number(m["joules"],2),17,ink,500,"end")
    line(44,y+21,1065,y+21)
for x,col,title in [(389,slate,"Rete attiva"),(568,orange,"Ramo scartato")]:
    line(x,410,x+25,410,col,11)
    text(x+34,416,title,16,muted)
text(44,469,"Differenza di MSE per coppia",23,ink,700)
text(44,501,"PERSIST meno CF   /   × 1.000",16,muted)
text(44,554,"PERSIST ha",17,orange,600)
text(44,577,"più errore",17,orange,600)
text(44,678,"PERSIST ha",17,teal,600)
text(44,701,"meno errore",17,teal,600)
d = [1000*(x-y) for x,y in zip(data["PERSIST"]["paired"]["suspended"],data["CF"]["paired"]["suspended"])]
scale = 80/max(max(map(abs,d)),1e-8)
line(194,625,1065,625,ink,1.5)
for j,v in enumerate(d):
    x = 239+86*j
    y = 625-v*scale
    col = teal if v<0 else orange if v>0 else muted
    line(x,625,x,y,col,32)
    text(x,y+(19 if v<0 else -9),number(v,3),15,col,600,"middle")
    text(x,753,str(j+1),16,ink,600,"middle")
text(44,753,"Coppia",16,muted)
text(44,796,"¹ Errore alla fine del terzo ciclo di assenza, prima di ogni aggiornamento nel ciclo di rientro.",16,muted)
text(44,821,"Coppie dispari da STR a IID, pari da IID a STR. I joule riguardano la scheda intera durante i 37 cicli.",16,muted)
ET.indent(svg)
Path("costi.svg").write_text(ET.tostring(svg,encoding="unicode")+"\n",encoding="utf-8",newline="\n")
