"""The projection used by the T494 estimate, drawn from the velocity columns only."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import CubicSpline
from motion import HERE, estimate, read_vectors, unit

INK="#19354a"
TEAL="#006e72"
RUST="#b34b22"
SOFT="#607687"


def panel(ax, mission):
    _,t,v=read_vectors(mission)
    _,te,V=read_vectors(mission+"_Earth")
    result=estimate(t,v,te,V)
    u,earth=CubicSpline(t,v),CubicSpline(te,V)
    local,exchange=result["t_speed_s"],result["t_exchange_s"]
    p=-unit(u(local,1))
    axis=unit(earth(exchange))
    yaxis=unit(p-(p@axis)*axis)
    scale=result["estimated_km"]
    points=np.array([p+u.integrate(local,x)/scale for x in np.linspace(local,exchange,151)])
    x,y=points@axis,points@yaxis
    a,b=x[0],y[0]
    h=y[-1]
    direction=np.sign(a)
    ax.axis("off")
    ax.set_aspect("equal")
    ax.set(xlim=(a/2-1.03,a/2+1.03),ylim=(-.33,1.77))
    ax.set_title(mission,fontsize=15,weight="bold",loc="center",color=INK,pad=3)
    ax.plot([0,0],[0,h+.05],color=SOFT,lw=1.55,ls="--")
    ax.plot([0,a],[0,b],color=TEAL,lw=2.7)
    ax.plot([a,0],[b,b],color=RUST,lw=1.65,ls=":")
    ax.plot([.058*direction,.058*direction,0],[b,b-.058,b-.058],color=RUST,lw=1.2)
    ax.plot(x,y,color=INK,lw=2.2)
    ax.annotate("",(x[91],y[91]),(x[70],y[70]),arrowprops=dict(color=INK,arrowstyle="-|>",lw=1.9,mutation_scale=14))
    ax.scatter([a,0],[b,h],s=50,c=[TEAL,RUST],zorder=5)
    ax.scatter([0],[0],s=110,color=INK,zorder=4)
    ax.text(0,-.134,"Earth",ha="center",color=INK,weight="bold",size=11)
    ax.text(a+.067*direction,b+.015,"Speed peak",ha="right" if a<0 else "left",va="center",size=10,color=TEAL)
    ax.text(.0,h+.10,"Flow reverses",ha="center",color=RUST,size=10)
    ax.text(a*.47,b+.052,f"{abs(result['projected_km']):,.0f} km",ha="center",size=10,color=RUST)
    ax.text(a*.55+direction*.12,b*.47-.072,f"{scale:,.0f} km",ha="center",rotation=np.degrees(np.arctan(b/a)),
            va="center",fontsize=11,color=TEAL,weight="bold")
    ax.annotate("",(a/2+.52,-.23),(a/2-.52,-.23),arrowprops=dict(color=INK,arrowstyle="->",lw=1.3))
    ax.text(a/2,-.33,"Earth’s orbital motion",ha="center",color=SOFT,fontsize=10)


if __name__=="__main__":
    fig,axes=plt.subplots(1,2,figsize=(9.1,5.6),dpi=155)
    fig.subplots_adjust(left=.04,right=.96,top=.791,bottom=.155,wspace=.105)
    fig.text(.055,.925,"How the second turn fixes a distance",fontsize=19,weight="bold",color=INK)
    fig.text(.055,.868,"The orange distance is the part of the motion along Earth’s orbit. The teal line is the inferred radius.",size=10.6,color=SOFT)
    for ax,m in zip(axes,("Juno","BepiColombo")):
        panel(ax,m)
    fig.text(.055,.055,"JPL Horizons  ·  Projected views, each with its own scale  ·  Earth shown as a point  ·  Distances from Earth’s centre",size=9,color=SOFT)
    fig.savefig(HERE/"turns.png")
    plt.close(fig)

