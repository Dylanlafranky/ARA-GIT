"""Render the static geometry comparison used in the research note."""
from pathlib import Path
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc,Circle,Polygon

ink,grey,rule="#112f41","#475e6f","#b4c5cc"
teal,blue,gold="#007561","#245b9c","#a94a12"
plt.rcParams.update({"text.color":ink,"font.family":"DejaVu Sans","font.size":11})
fig=plt.figure(figsize=(13.5,5.8),facecolor="white")
fig.text(.033,.91,"Where the quarter turn appears",weight="bold",size=21)
fig.text(.033,.845,"The first view compares two measurements. The other two follow the same flash of light.",size=13,color=grey)
fig.add_artist(plt.Line2D([.033,.967],[.797,.797],color=rule,lw=.8))
for x in [.338,.661]:
    fig.add_artist(plt.Line2D([x,x],[.095,.75],color=rule,lw=.8))
def frame(x,title,info,foot):
    fig.text(x,.717,title,weight="bold",size=14)
    fig.text(x,.662,info,size=11,color=grey)
    a=fig.add_axes([x+.018,.196,.252,.429])
    a.set_aspect("equal")
    a.axis("off")
    fig.text(x,.093,foot,size=11,linespacing=1.45)
    return a

a=frame(.033,"1   Gravity and clocks","Each point describes a spherical exterior.",
        "From 0 to 2 on the July Connection cut, the\nangle moves through one quarter turn.")
a.set(xlim=(-.23,1.19),ylim=(-.22,1.18))
a.plot([0,0,1.05],[1.05,0,0],c=ink,lw=1.1)
a.add_patch(Arc((0,0),2,2,theta1=0,theta2=90,color=teal,lw=3))
v=math.sqrt(.5)
a.plot([0,v,v],[v,v,0],c=rule,lw=1,ls="--")
a.plot([0,v],[0,v],lw=1.6,color=gold)
a.add_patch(Arc((0,0),.52,.52,theta1=45,theta2=90,color=gold,lw=1.3))
a.scatter([0,1],[1,0],s=42,color=teal,zorder=4)
a.scatter(v,v,s=64,color=gold,zorder=4)
a.text(.07,1.045,"0   weak limit",color=teal,size=10)
a.text(.81,.78,"1   ridge",color=gold,weight="bold")
a.text(.25,.405,"45°",ha="center",color=gold)
a.text(1.06,.06,"2",color=teal,weight="bold")
a.text(.51,-.147,"Escape speed / c",ha="center")
a.text(-.121,.52,"Relative clock rate",ha="center",rotation=90,va="center")

b=frame(.356,"2   Through time","One line of space, with time plotted as ct.",
        "The two rays bound a 90° wedge here.\nStretching the time axis changes the angle.")
b.set(xlim=(-1.52,1.52),ylim=(-.42,2.04))
b.add_patch(Polygon([[0,0],[-1.34,1.34],[1.34,1.34]],facecolor="#e8f2f8",ec="none"))
b.plot([0,0],[0,1.8],lw=1,c=rule)
b.plot([-1.42,1.42],[0,0],lw=1,c=rule)
b.plot([-1.34,0,1.34],[1.34,0,1.34],color=blue,lw=2.3)
b.plot([-1,1],[1,1],ls="--",lw=1.8,c=teal)
b.add_patch(Arc((0,0),.83,.83,theta1=45,theta2=135,color=gold,lw=1.6))
b.text(.03,.57,"90°",color=gold,ha="center",backgroundcolor="#e8f2f8",weight="bold")
b.text(.06,1.78,"ct",color=grey,va="center")
b.text(1.36,-.22,"x",color=grey)
b.text(0,1.13,"One instant",color=teal,ha="center",backgroundcolor="#e8f2f8")
b.scatter(0,0,c=ink,s=45,zorder=5)
b.text(0,-.26,"Flash",ha="center")
b.scatter(1,1,c=gold,s=55,zorder=5)
b.text(1.10,.75,"Us",color=gold,weight="bold")

d=frame(.682,"3   At that instant","A plane through the spherical wavefront.",
        "We receive light along one direction.\nThe wavefront surrounds the source.")
d.set(xlim=(-1.53,1.53),ylim=(-1.29,1.29))
d.add_patch(Circle((0,0),1,facecolor="#e7f4f0",edgecolor=teal,lw=2.5))
d.plot([-1,1],[0,0],ls="--",lw=1.8,c=teal)
d.annotate("",xy=(.94,0),xytext=(0,0),arrowprops={"color":blue,"arrowstyle":"->","lw":2.3})
d.scatter(0,0,c=ink,s=45,zorder=5)
d.scatter(1,0,c=gold,s=55,zorder=5)
d.text(0,-.24,"Source",ha="center")
d.text(.49,.115,"ct",color=blue,ha="center")
d.text(1.11,-.047,"Us",color=gold,weight="bold")
fig.savefig(Path(__file__).with_name("geometry.png"),dpi=145)
plt.close(fig)
