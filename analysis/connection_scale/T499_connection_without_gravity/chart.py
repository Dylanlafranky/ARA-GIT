"""Draw the matched median changes from saved T499 scores. Standard library."""
import csv
import statistics as st
from pathlib import Path
from xml.etree import ElementTree as ET

root=Path(__file__).resolve().parent
with (root/"results/rig_contrasts.csv").open(encoding="utf-8",newline="") as f:
    rows=[r for r in csv.DictReader(f) if r["metric"]=="V"]
svg=ET.Element("svg",xmlns="http://www.w3.org/2000/svg",viewBox="0 0 1120 621",width="1120",height="621",
               role="img",**{"aria-labelledby":"title desc"})
ET.SubElement(svg,"title",id="title").text="Pressure disagreement across matched settings"
ET.SubElement(svg,"desc",id="desc").text="All 36 valve comparisons fall as switching improves. Only 8 of 48 pump comparisons fall when leakage stops."
def add(kind,**attr):
    return ET.SubElement(svg,kind,{k.replace("_","-"):str(v) for k,v in attr.items()})
def txt(x,y,msg,size=16,color="#203947",weight=400,align="start"):
    add("text",x=x,y=y,font_family="Segoe UI, Arial, sans-serif",font_size=size,font_weight=weight,
        text_anchor=align,fill=color).text=msg
def line(x,y,i,j,c):
    add("line",x1=x,y1=y,x2=i,y2=j,stroke=c,stroke_width=1)
def y(v):
    return 463-(v-.158)*26700
add("rect",width=1120,height=621,fill="#fbfaf6")
txt(42,41,"ARA    /    CONNECTION AND SCALE                                            T499     •     HYDRAULIC RIG",14,"#486373",600)
txt(42,85,"The same pressure reading tells two different stories",33,"#182e3a",650)
txt(42,118,"Each thin line holds the other three settings fixed. The heavy line joins the medians.",18)
for left,label,arm,col,xt in [(100,"Valve switching","valve","#007267",["73","80","90","100"]),
                              (660,"Pump leakage","pump","#ad4927",["Severe","Weak","None"])]:
    data=[r for r in rows if r["arm"]==arm]
    keys=["first","second","third","fourth"][:len(xt)]
    values=[[float(r[k]) for k in keys] for r in data]
    assert all(.158 <= a <= .168 for v in values for a in v)
    xs=[left+370*j/(len(xt)-1) for j in range(len(xt))]
    txt(left,166,label,22,col,650)
    for t in range(158,169,2):
        line(left-5,y(t/1000),left+375,y(t/1000),"#dce0db")
        txt(left-13,y(t/1000)+5,f"{t/1000:.3f}",14,"#516672",400,"end")
    for i,x in enumerate(xs):
        txt(x,490,xt[i],16,"#203947",600,"middle")
    medians=[st.median(seq) for seq in zip(*values)]
    for v in values+[medians]:
        strong=v is medians
        add("polyline",points=" ".join(f"{x:.2f},{y(w):.2f}" for x,w in zip(xs,v)),fill="none",
            stroke=col,stroke_opacity=1 if strong else .20,stroke_width=4 if strong else 1.45)
    for x,m in zip(xs,medians):
        add("circle",cx=x,cy=y(m),r=5.5,fill=col,stroke="white",stroke_width=1.6)
    n=sum(v[-1]<v[0] for v in values)
    txt(left,530,f"{n} of {len(values)} end lower",21,col,650)
line(42,553,1075,553,"#cdd6d6")
txt(42,581,"Vertical axis shows mean squared relative pressure difference V, on the same expanded scale in both panels.",15)
txt(42,605,"ZeMA / UCI   •   1,449 stable cycles on one rig   •   Fixed test order limits causal interpretation.",14,"#486373")
ET.indent(svg)
ET.ElementTree(svg).write(root/"matched.svg",encoding="utf-8",xml_declaration=True)
