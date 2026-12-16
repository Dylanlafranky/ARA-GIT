"""Static scientific figures for the calibration path and the fresh conditions."""
from pathlib import Path
from argparse import ArgumentParser
from plan import read
from metrics import SOURCE
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D

ink='#132e3d'
muted='#415e6b'
grid='#dbe4e6'
green='#00776c'
blue='#1c599f'
orange='#ab480d'
violet='#724598'
light='#e3f1ea'

def common(ax):
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0,pad=6,colors=muted)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color=grid,linewidth=.7)
def head(fig,title,sub):
    fig.text(.066,.939,title,weight='bold',size=18)
    fig.text(.066,.891,sub,color=muted,size=11)

def source(out):
    data=[r for r in read(out/'centre_paths.csv') if r['case']==SOURCE]
    ref=next(r for r in read(out/'calibration.csv') if float(r['central'])==1)
    def get(k):return np.array([float(d[k]) for d in data])
    def ms(k):return float(ref[k])*float(ref['tau_ms'])
    t=get('ms')
    b,v,h=ms('B'),ms('V'),ms('H')
    fig=plt.figure(figsize=(10.3,6.25))
    head(fig,'Two events in the same release','Eight turns   /   15 mm pitch   /   End mass 5% of wire mass   /   Original example')
    top=fig.add_axes([.115,.554,.825,.237])
    low=fig.add_axes([.115,.174,.825,.255])
    for ax in (top,low):
        common(ax)
        ax.set_xlim(2.4,8.55)
        ax.set_xticks(np.arange(3,9))
        ax.axvline(b,ls=(0,(3,3)),lw=1.3,color=green)
        ax.axvline(h,ls=(0,(3,3)),lw=1.3,color=violet)
    top.axhspan(.90,1.10,color=light,zorder=-1)
    top.plot(t,get('spring'),color=ink,lw=2.3)
    top.set_ylim(.02,1.73)
    top.set_yticks([.5,1,1.5])
    top.set_xticklabels([])
    top.set_ylabel('Spring ARA',labelpad=10)
    for x,label,col,k in [(b,'Rate exchange',green,'B_spring'),(h,'Half-coil at 1%',violet,'H_spring')]:
        y=float(ref[k])
        top.scatter([x],[y],color=col,edgecolor='white',s=75,zorder=4)
        top.text(x,1.83,label,ha='center',color=col,weight='bold')
        top.text(x+.105,y+.20,f'{y:.3f}',color=col,weight='bold')
    top.text(8.5,1.16,'Ridge at 1',ha='right',color=green)
    low.axhline(0,color=muted,lw=1)
    for k,c,label,loc in [('rate_i_uW',blue,'Coil 4',3.9),('rate_next_uW',orange,'Coil 5',5.6)]:
        low.plot(t,get(k),lw=2.2,color=c)
        low.text(loc,94,label,color=c,ha='center',weight='bold')
    low.set_ylim(-7,107)
    low.set_yticks([0,25,50,75])
    low.set_ylabel('Release rate (µW)',labelpad=9)
    low.set_xlabel('Time since release (ms)',labelpad=8)
    low.scatter([b],[float(ref['common_uW'])],s=64,color=green,edgecolor='white',zorder=5)
    low.text(h+.1,52,'Coil 4 reaches peak speed\nwithin 0.003 ms of this point',color=violet,fontsize=10)
    fig.text(.066,.037,'The shaded strip is the 0.90–1.10 test band. The rates measure loss of stored elastic energy in each turn.',color=muted,fontsize=10)
    fig.savefig(out/'two_events.png',dpi=160)
    plt.close(fig)

def spread(out):
    a=read(out/'primary_centres.csv')
    b=read(out/'smooth_centres.csv')
    fig=plt.figure(figsize=(10.3,7.4))
    head(fig,'Where the two central coils trade the lead','Whole-spring ARA when their elastic release rates cross   /   40 matched geometries and loads')
    ax=fig.add_axes([.12,.175,.81,.625])
    common(ax)
    ax.axvspan(.9,1.1,color=light,zorder=-3)
    ax.grid(False)
    ax.axvline(1,color=green,lw=1.15)
    for j,m in enumerate((0,5,15,50)):
        sel=[(x,y) for x,y in zip(a,b) if float(x['load'])==m]
        for i,(r,s) in enumerate(sel):
            assert r['case']==s['case']
            u,v=float(r['B_spring']),float(s['B_spring'])
            y=j*12+i
            ax.plot([u,v],[y,y],color='#abbfc7',lw=1,zorder=1)
            ax.scatter(u,y,c=blue,s=25,zorder=2)
            ax.scatter(v,y,c=orange,s=23,marker='D',zorder=2)
        if j: ax.axhline(j*12-1.5,color=grid,lw=1)
    ax.set_ylim(46,-1)
    ax.set_xlim(.89,1.225)
    ax.set_yticks([4.5,16.5,28.5,40.5],['0%','5%','15%','50%'])
    ax.set_ylabel('End mass / wire mass',labelpad=8)
    ax.set_xticks([.9,.95,1,1.05,1.1,1.15,1.2])
    ax.set_xlabel('Whole-spring ARA at the rate exchange',labelpad=7)
    handles=[Line2D([],[],lw=0,marker=mark,ms=7,color=c,label=l) for mark,c,l in
        [('o',blue,'Original release'),('D',orange,'Smoother initial deflection')]]
    ax.legend(handles=handles,ncol=2,loc='lower left',bbox_to_anchor=(0,1.01),frameon=False,borderaxespad=0)
    ax.text(1.,1.025,'Shading marks 1 ± 0.10',transform=ax.transAxes,ha='right',color=green,fontsize=10)
    fig.text(.066,.05,'Each row joins the same spring under two preparations. Per group, turns increase from 4 to 12 in pairs of 12 and 18 mm pitch.',fontsize=9.8,color=muted)
    fig.savefig(out/'ridge_shift.png',dpi=160)
    plt.close(fig)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    out=p.parse_args().out
    matplotlib.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'font.family':'DejaVu Sans','font.size':11})
    source(out)
    spread(out)
