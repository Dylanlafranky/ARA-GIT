"""Make the geometry-first study plate using only the scored tables."""
import csv
from pathlib import Path
import argparse
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt

NAVY = "#18334a"
BLUE = "#275eab"
GREEN = "#007c72"
RUST = "#b34c25"
MUTED = "#4c6274"
BG = "#fbfcfd"


def draw(out):
    def rows(name):
        with (out/name).open(encoding="utf8") as f:
            return list(csv.DictReader(f))
    def vec(a,key):
        return np.array([float(s[key]) for s in a])
    history = rows("example_paths.csv")
    data = {k:[s for s in history if s["id"]==k] for k in ("R030","R246","R462")}
    times = vec(data["R246"],"t_over_H")
    queries = rows("turn_scores.csv")
    mpl.rcParams.update({"font.family":"DejaVu Sans","text.color":NAVY,
                         "axes.labelcolor":MUTED,"xtick.color":MUTED,"ytick.color":MUTED,
                         "axes.titleweight":"bold","axes.labelsize":10,"xtick.labelsize":9.5,
                         "ytick.labelsize":9.5,"legend.fontsize":9.5,"legend.frameon":False,
                         "axes.spines.top":False,"axes.spines.right":False,"axes.spines.left":False,
                         "axes.edgecolor":"#a2b2c0","axes.facecolor":BG})
    fig = plt.figure(figsize=(13.5,9.6),facecolor=BG)
    fig.text(.064,.952,"T478    /    COUPLED MECHANICS                                      SIMULATED   •   14 DEC 2026",color=GREEN,weight="bold",size=10)
    fig.text(.064,.899,"A spring can carry energy through its peak",size=23,weight="bold")
    fig.text(.064,.862,"The spring’s own scale runs from unloaded (0) through half its stored energy (1) to peak load (2).",size=12,color=MUTED)
    grid=fig.add_gridspec(2,2,left=.073,right=.969,top=.762,bottom=.137,wspace=.228,hspace=.68)
    a,b,c,d = [fig.add_subplot(grid[i,j]) for i in range(2) for j in range(2)]
    def setup(ax, title, unit, xlabel="Time from peak  ·  storage cycles H"):
        ax.set_title(title,loc="left",pad=33,fontsize=13)
        ax.set_ylabel(unit,labelpad=7)
        ax.set_xlabel(xlabel,labelpad=6)
        ax.tick_params(length=0,pad=6)
        ax.grid(axis="y",color="#dbe4ea",linewidth=.8)
        ax.set_axisbelow(True)
        ax.margins(x=.012)
    def legend(ax, n):
        ax.legend(ncol=n,loc="lower left",bbox_to_anchor=(0,1.007),borderaxespad=0,
                  handlelength=2,handletextpad=.55,columnspacing=1.3)
    setup(a,"01   Same duration ratio, different path","Spring energy cut  x")
    setup(b,"02   Which elements carry a load?","Active elements  ·  count")
    for key, name, color, style in [("R030","Fixed",BLUE,"--"),("R246","Slack",GREEN,"-"),("R462","Effective",RUST,":")]:
        tr = data[key]
        if key=="R462":
            a.plot(times[::8],vec(tr,"spring_x")[::8],"o",mfc=BG,mec=color,ms=4, label=name)
        else:
            a.plot(times,vec(tr,"spring_x"),color=color,ls=style,lw=2.15,label=name)
        b.step(times,vec(tr,"active_links"),color=color,ls=style,lw=2.3,where="post",label=name)
    for ax in (a,b):
        ax.set_xticks(np.arange(0,1.51,.25))
        ax.axvline(.5,color=MUTED,lw=.8,alpha=.45)
        legend(ax,3)
    a.set_yticks(np.arange(0,2.1,.5))
    a.axhline(1,color=MUTED,lw=.9,alpha=.55)
    b.set_yticks(range(5))
    b.set_ylim(-.16,4.24)
    setup(c,"03   Where the released energy goes","Energy change  ·  mJ","Elapsed time from peak  ·  seconds")
    tr = data["R246"][:65]
    seconds = vec(tr,"t_s")
    for field, color, label in [("W1_J",BLUE,"Left arm"),("W2_J",RUST,"Right arm"),("U_J",GREEN,"Spring")]:
        values=vec(tr,field)*1e3
        values-=values[0]
        c.plot(seconds,values,color=color,lw=2.3,label=label)
        dy = {"W1_J":0,"W2_J":-5.5,"U_J":6}[field]
        c.annotate(f"{values[-1]:+.2f}",(seconds[-1],values[-1]),xytext=(5,dy),
                   textcoords="offset points",va="center",fontsize=9.5,color=color,weight="bold")
    c.axhline(0,lw=1,color=MUTED,alpha=.6)
    c.set_xlim(-.006,.835)
    c.set_xticks([0,.2,.4,.6,seconds[-1]],labels=["0","0.2","0.4","0.6","0.738"])
    c.set_ylim(-11,17)
    legend(c,3)
    setup(d,"04   Next-turn timing error across the grid","Mean absolute error  ·  % of H","Starting spring energy cut  x")
    for k,field,name,color,style in [("fixed","error_H","Fixed · circle",BLUE,"--"),
            ("slack","error_H","Slack · circle",GREEN,"-"),("slack","straight_error_H","Slack · straight",RUST,":")]:
        group=[r for r in queries if r["kind"]==k]
        x=vec(group,"x")
        levels=np.unique(x)
        err=100*vec(group,field)
        y=[err[x==t].mean() for t in levels]
        d.plot(levels,y,marker="o",ms=4,lw=2.1,ls=style,color=color,label=name)
    d.set_xticks([.1,.5,1.,1.5,1.9])
    d.set_ylim(-.45,9.5)
    legend(d,3)
    fig.text(.064,.057,"DERIVED   01–02   R030, R246 and R462 · 193 samples each, normalized to each spring’s own H.   03   R246 · first release, 65 samples.",size=9.6,color=MUTED)
    fig.text(.064,.034,"04   All 1,296 starts per law · both directions. The effective law overlays the slack result. Synthetic calibration, no physical observations.",size=9.6,color=MUTED)
    fig.savefig(out/"T478_geometry.png",dpi=165)
    plt.close(fig)
    plt.imsave(out/"preview.png",plt.imread(out/"T478_geometry.png")[::2,::2])


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("out",type=Path)
    draw(p.parse_args().out)
