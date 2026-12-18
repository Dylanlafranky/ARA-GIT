"""Participant medians over completed rises and falls. No forecasts in this plot."""
from argparse import ArgumentParser
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import numpy as np
from fetch import ROOT
from motion import trailing, turns
from test import HERE, write, digest


def profiles(folder,cache,dest):
    with (folder/"inputs.csv").open(encoding="utf8") as f:
        inputs=list(csv.DictReader(f))
    with (folder/"profiles.csv").open(encoding="utf8") as f:
        stats=list(csv.DictReader(f))
    levels = np.linspace(0,1,201)
    output=[]
    for r in inputs:
        fs=int(r["fs"])
        path=cache/"later"/(r["record"]+".npy")
        assert digest(path)==r["sha256"]
        y=trailing(np.load(path,allow_pickle=False),fs,.2)
        pts=list(turns(y,fs,.2))
        curves={"rise":[],"fall":[]}
        for p,q in zip(pts[6:-1],pts[7:]):
            if p.first<fs*60:
                continue
            val=y[p.last:q.first+1]
            moment=np.arange(p.last,q.first+1)/fs
            z=2*(val-min(p.value,q.value))/abs(q.value-p.value)
            side="rise" if q.value>p.value else "fall"
            curves[side].append(np.interp(p.time+levels*(q.time-p.time),moment,z))
        for side,prof in curves.items():
            med=np.median(prof,axis=0)
            ref=next(s for s in stats if s["direction"]==side and s["record"]==r["record"])
            assert abs(med[100]-float(ref["midpoint_position"]))<1e-9
            output.append((side,med))
    rows=[]
    for side in ("rise","fall"):
        q=np.percentile([a for di,a in output if di==side],[25,50,75],axis=0)
        x=np.median([float(r["midpoint_time"]) for r in stats if r["direction"]==side])
        for t,(low,mid,high) in zip(levels,q.T):
            rows.append(dict(side=side,fraction=t,lower=low,midpoint=mid,upper=high,ridge_time=x))
    write(dest,rows)
    return rows


def draw(rows,dest):
    ink,grey,pale="#173348","#536778","#dae3e8"
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,"text.color":ink,
                         "xtick.color":grey,"ytick.color":grey,"axes.spines.top":False,
                         "axes.spines.right":False,"axes.spines.left":False,"axes.edgecolor":pale})
    fig,axes=plt.subplots(1,2,figsize=(10,4.95))
    fig.subplots_adjust(left=.093,right=.957,top=.70,bottom=.235,wspace=.22)
    fig.text(.043,.917,"The same height comes at different times",fontsize=18,weight="bold")
    fig.text(.044,.85,"Respiration signal   /   20 people   /   Each rise and fall runs from 0% to 100% of its own duration",fontsize=11,color=grey)
    for ax,side,color in zip(axes,("rise","fall"),("#087768","#a04821")):
        s=[r for r in rows if r["side"]==side]
        x,low,mid,high=np.array([[q[k] for q in s] for k in ("fraction","lower","midpoint","upper")])
        time=s[0]["ridge_time"]
        ax.set_xlim(-.003,1.003)
        ax.set_ylim(-.03,2.035)
        ax.set_yticks([0,.5,1,1.5,2],["0","0.5","1","1.5","2"])
        ax.set_xticks([0,.25,.5,.75,1],["0%","25%","50%","75%","100%"])
        ax.set_axisbelow(True)
        ax.tick_params(length=0,pad=6)
        ax.axhline(1,color="#94a8b5",lw=1.1)
        ax.axvline(.5,ls=":",color="#9db1ba",lw=1.2)
        ax.fill_between(x,low,high,color=color,alpha=.15,edgecolor="none")
        ax.plot(x,1+(-1 if side=="rise" else 1)*np.cos(np.pi*x),color=grey,ls=(0,(4,3)),lw=1.5)
        ax.plot(x,mid,color=color,lw=2.9)
        ax.vlines(time,0,1,color=color,lw=1.3,linestyle=(0,(2,2)))
        ax.scatter(time,1,color=color,s=49,zorder=4)
        offset=(-19,23) if side=="rise" else (33,26)
        ax.annotate(f"{time:.1%}", xy=(time,1),xytext=offset,textcoords="offset points",
                    ha="right" if side=="rise" else "left",color=color,weight="bold",fontsize=14,
                    arrowprops=dict(arrowstyle="-",color=color,lw=1.2,shrinkB=6))
        ax.set_title("Rising signal" if side=="rise" else "Falling signal",loc="left",color=color,
                     fontsize=13,weight="bold",pad=12)
    axes[0].set_ylabel("ARA position",labelpad=7,color=ink)
    handles=[Line2D([],[],color=ink,lw=2.6),Patch(facecolor="#d5e4e6"),Line2D([],[],ls="--",color=grey)]
    fig.legend(handles,["Median profile","Middle 50% of people","Symmetric circle"],frameon=False,
               ncol=3,loc="lower center",bbox_to_anchor=(.5,.064),fontsize=10.5)
    fig.text(.5,.027,"Dots show median first crossing of 1.00.  Source   PhysioNet Fantasia v1.0.0, minutes 70–80.",ha="center",fontsize=9.5,color=grey)
    fig.savefig(dest,dpi=155)
    plt.close(fig)


if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("out",type=Path)
    p.add_argument("--cache",type=Path,default=ROOT)
    args=p.parse_args()
    args.out.mkdir(exist_ok=False)
    draw(profiles(HERE/"shape_later",args.cache,args.out/"profile.csv"),args.out/"profile.png")

