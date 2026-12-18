"""Draw the first eligible top turn, with the preceding ruler kept fixed."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from linear import HERE, assess, excursions, source

t, y = source(1)
records = list(excursions(t,y))
r = assess(1)[0][0]
assert r["direction"]=="top" and r["turn"]==2
a,b = records[:2]
x = 2*(y-a["value"])/(b["value"]-a["value"])
top = r["observed_s"]
pred = r["h_in"]+(b["turn"]-a["turn"])/3
ink,muted,grid,teal,orange,blue = "#152e42","#475f73","#dce4e8","#007c70","#ad4b1a","#2960a1"
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"text.color":ink,
                    "xtick.color":muted,"ytick.color":ink,"axes.spines.top":False,
                    "axes.spines.left":False,"axes.spines.right":False,"axes.edgecolor":grid})
fig, (ax,close) = plt.subplots(2,1,figsize=(9.3,6.5),gridspec_kw={"height_ratios":[1,1.15]})
fig.subplots_adjust(left=.109,right=.965,top=.81,bottom=.14,hspace=.66)
fig.text(.055,.944,"One spring, two ways to locate the turn",size=18,weight="bold")
fig.text(.055,.891,"Run 1  /  First scored turn     •     Dots are camera samples. Time runs left to right.",color=muted)
for axis in (ax,close):
    axis.tick_params(length=0,pad=6)
    axis.grid(axis="y",color=grid,lw=.85,zorder=0)
    axis.plot(t,x,"-o",lw=1.6,ms=4.6,color=ink,zorder=3)
    axis.set_axisbelow(True)
ax.set(xlim=(.226,1.255),ylim=(2.24,-.24),xticks=[.3,.5,.7,.9,1.1,1.25],yticks=[0,1,2])
ax.set_yticklabels(["0","1","2"])
ax.axvspan(.86,1.21,facecolor="#ecf5f5",zorder=-1)
ax.annotate("Previous top",(a["turn"],0),xytext=(.248,.85),fontsize=10,
            arrowprops=dict(arrowstyle="-",color=muted,shrinkB=6))
ax.annotate("Previous bottom",(b["turn"],2),xytext=(.665,1.37),fontsize=10,
            arrowprops=dict(arrowstyle="-",color=muted,shrinkB=5))
ax.text(1.033,1.86,"Next turn",weight="bold",color=teal,ha="center")
ax.text(0,1.07,"Vertical position on the previous 0–2 diameter",weight="bold",transform=ax.transAxes)
close.set(xlim=(.86,1.21),ylim=(.94,-.10),xticks=[.9,.95,1,1.05,1.1,1.15,1.2],
          yticks=[0,.25,.50,.75],yticklabels=["0","0.25","0.50","0.75"])
close.text(0,1.12,"The same heights on the way up and back",weight="bold",transform=close.transAxes)
for key,d,c in (("q",.25,teal),("h",.50,blue)):
    marks=[r[key+"_in"],r[key+"_out"]]
    close.plot(marks,[d,d],lw=1.6,marker="o",markersize=7,color=c,zorder=5)
    close.plot(np.mean(marks),d,"D",ms=6,color=c,zorder=6)
    close.text(np.mean(marks),d-.055,f"Midpoint {np.mean(marks):.3f} s",ha="center",color=c,size=10)
close.scatter([top],[r["miss_on_diameter"]],s=76,color=orange,zorder=6)
close.annotate(f"Recorded top {top:.3f} s",(top,r["miss_on_diameter"]),(.863,.018),fontsize=10,
               arrowprops=dict(arrowstyle="-",color=orange,shrinkB=6),color=orange,weight="bold")
close.text(1.034,.84,f"From the incoming 0.50 mark and previous half-cycle    {pred:.3f} s",
           ha="center",size=10,color=blue)
close.set_xlabel("Elapsed time (seconds)",color=muted,labelpad=7)
fig.text(.055,.023,"Source   M. P. M. de Souza  /  Zenodo 23121777, Table 3  /  Smoothed displacement, CC BY 4.0",size=9,color=muted)
fig.savefig(HERE/"first_turn.png",dpi=150)

