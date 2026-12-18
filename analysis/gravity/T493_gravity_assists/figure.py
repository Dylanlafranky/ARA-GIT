"""Static science figure for the notebook. Same two projected coordinates as geometry.py."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.lines import Line2D
import numpy as np

from flyby import CASES, HERE
from geometry import sample

INK = "#18354D"
A, B = "#006D73", "#BE5126"
MUTED = "#586D80"


def make():
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 7.6), dpi=150, gridspec_kw={"width_ratios":[1.22,1]})
    fig.subplots_adjust(top=.795, bottom=.14, left=.055, right=.958, hspace=.20, wspace=.15)
    fig.text(.05,.936,"A slingshot in position and velocity",size=21,weight="bold",color=INK)
    fig.text(.05,.89,"Same passage in each row. Each velocity arrow starts at zero on the right.",size=12,color=MUTED)
    fig.text(.05,.816,"Earth-centred flight path",weight="bold",color=INK,size=13)
    fig.text(.59,.816,"Circle traced by the arrow tip",weight="bold",color=INK,size=13)
    for n,m in enumerate(CASES):
        ax,bx = axes[n]
        for panel in (ax,bx):
            panel.set_aspect("equal")
            panel.set_axis_off()
        d=sample(m)
        r0, R = d["offset"],d["radius"]
        path = np.array(d["samples"])
        x,y,u,w = path[:,:4].T
        ax.set(xlim=(-107000,107000),ylim=(-47000,51000))
        ax.add_patch(Circle((0,0),6371,fc="#C1DEEF",ec=INK,lw=.9))
        ax.text(0,-16300,"Earth",ha="center",color=INK)
        ax.text(-105000,37000,m,weight="bold",color=INK,fontsize=13)
        ax.text(104000,37000,f"{path[200,5]:,.0f} km closest",ha="right",color=MUTED,fontsize=10)
        ax.plot([-25000,25000],[-38300]*2,color=MUTED,lw=1.2)
        ax.text(0,-34800,"50,000 km",ha="center",fontsize=9,color=MUTED)
        bx.set(xlim=(-.45*R,r0+1.33*R),ylim=(-1.38*R,1.30*R))
        bx.add_patch(Circle((r0,0),R,ec=MUTED,fill=False,ls=(0,(4,3)),lw=1.3))
        bx.plot(r0,0,"+",color=INK,ms=8)
        bx.plot(0,0,"o",color=INK,ms=4)
        bx.text(0,-.25*R,"0",ha="center",color=MUTED)
        bx.text(r0,-1.29*R,f"Radius {R:.3f} km/s",ha="center",color=INK,fontsize=10)
        for idx, side, color in [(0,slice(0,201),A),(-1,slice(200,None),B)]:
            ax.plot(x[side],y[side],color=color,lw=2.4)
            bx.plot(u[side],w[side],color=color,lw=2.6)
            ax.text(x[idx],y[idx]-9300,"In" if idx==0 else "Out",ha="center",color=color)
            bx.annotate("",(u[idx],w[idx]),(0,0),arrowprops=dict(arrowstyle="-|>",color=color, lw=1.4))
            ax.plot(x[idx],y[idx],"o",color=color,ms=5)
            bx.plot(u[idx],w[idx],"o",color=color,ms=5)
        bx.annotate("",(u[200],w[200]),(0,0),arrowprops=dict(arrowstyle="->",color=INK,lw=1.1))
    legend = [Line2D([],[],color=A,lw=2.5,label="Approach"),
              Line2D([],[],color=B,lw=2.5,label="Departure"),
              Line2D([],[],color=MUTED,ls="--",label="Predicted circle")]
    fig.legend(handles=legend,loc="lower center",ncol=3,bbox_to_anchor=(.5,.057),frameon=False,fontsize=11)
    fig.text(.05,.023,"JPL Horizons  ·  Each pass projected into its own plane  ·  Distances from Earth’s centre  ·  Velocity scales differ by row",color=MUTED,fontsize=9.7)
    fig.savefig(HERE/"flybys.png")
    plt.close(fig)


if __name__ == "__main__":
    make()

