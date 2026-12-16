"""Static T479 reading guide, generated entirely from the scored tables."""
from pathlib import Path
from argparse import ArgumentParser
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from score import read

ink='#162c3c'
slate='#476273'
gray='#d9e1e4'
teal='#057466'
sand='#fff0d2'
amber='#a65310'
purple='#7852a4'
blue='#2167aa'

def figure(out):
    mpl.rcParams.update({'font.size':11.5,'text.color':ink,'axes.labelcolor':ink,'xtick.color':slate,
        'ytick.color':slate,'figure.facecolor':'white','font.family':'DejaVu Sans'})
    fig=plt.figure(figsize=(12,9.5))
    fig.text(.064,.949,'The half-coil and the whole spring',fontsize=23,weight='bold')
    fig.text(.064,.91,'T479    /    Simulated helical wire    •    The whole releases from 2 towards 0. Shading marks 0.75 ± 0.10.',color=slate)
    ax=fig.add_axes([.10,.54,.802,.255])
    bx=fig.add_axes([.10,.136,.802,.235])
    for a,title,ns in [(ax,'A     When the chosen half has 1% left',[2,3,4,5,6,8,12]),
                       (bx,'B     When the most power crosses the join',[4,7,8,9,10,12])]:
        a.set_title(title,loc='left',pad=39,fontsize=14,weight='bold',color=ink)
        a.set_xlim(-.02,1.06)
        a.set_ylim(len(ns)-.5,-.5)
        a.set_yticks(range(len(ns)),ns)
        a.set_ylabel('Turns',labelpad=10)
        a.set_xticks([0,.2,.4,.6,.75,.9,1],[0,'0.2','0.4','0.6','0.75','0.9','1'])
        a.set_xlabel('Whole-spring ARA at the event',labelpad=8)
        a.axvspan(.65,.85,color=sand,zorder=-3)
        a.axvline(.75,color=amber,linewidth=1,linestyle='dashed',zorder=-1)
        a.grid(axis='y',color=gray,lw=.7,zorder=-2)
        a.tick_params(length=0,pad=5)
        for s in a.spines.values():
            s.set_visible(False)
    ax.text(1.045,1.035,'Absent',transform=ax.transAxes,ha='center',color=slate,size=10)
    colors=[teal,blue,purple]
    markers=['o','D','^']
    for a,labels in ((ax,['0','15','100']),(bx,['0','5','50'])):
        handles=[Line2D([],[],lw=0,marker=m,color=c,ms=7,label=x+'%') for c,m,x in zip(colors,markers,labels)]
        a.legend(handles=handles,loc='lower left',bbox_to_anchor=(.31,1.005),ncol=3,frameon=False,
                 handletextpad=.25,columnspacing=1.2,borderaxespad=0)
        a.text(0,1.076,'End mass / wire mass',transform=a.transAxes,va='center',fontsize=10.5,color=slate)
    s=read(out/'primary.csv')
    for i,n in enumerate([2,3,4,5,6,8,12]):
        entries=[r for r in s if int(r['turns'])==n]
        count=sum(not r['empty_spring'] for r in entries)
        ax.text(1.045,i,str(count)+' / 6',transform=ax.get_yaxis_transform(),ha='center',va='center',color=slate,size=10)
        for idx,r in enumerate(entries):
            if not r['empty_spring']:
                continue
            j=idx%3
            ax.scatter(float(r['empty_spring']),i+(idx-2.5)*.14,s=38,marker=markers[j],color=colors[j],zorder=3)
    ax.text(.64,1.077,'Top to bottom per row, 10 then 20 mm pitch',transform=ax.transAxes,va='center',color=slate,size=9.4)
    s=read(out/'power96.csv')
    for i,n in enumerate([4,7,8,9,10,12]):
        entries=[r for r in s if int(r['turns'])==n]
        pt=[float(r['peak_spring']) for r in entries]
        bx.plot(pt,[i]*3,color=slate,lw=1.4,zorder=2)
        for j,x in enumerate(pt):
            bx.scatter(x,i,color=colors[j],marker=markers[j],s=54,zorder=3)
    bx.text(.7,1.077,'All at 15 mm pitch',transform=bx.transAxes,va='center',color=slate,size=10.5)
    fig.text(.064,.037,'Each mark represents one configuration. An absent event means the half had more than 1% left throughout the first release.',fontsize=10.3,color=slate)
    fig.savefig(out/'spring_events.png',dpi=159)
    plt.close(fig)

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('output',type=Path)
    figure(p.parse_args().output)
