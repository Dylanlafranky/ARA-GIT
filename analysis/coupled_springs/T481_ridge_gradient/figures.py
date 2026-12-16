"""Static figures for the T481 notebook. All curves come from archived runs."""
from model import read
from pathlib import Path
from argparse import ArgumentParser
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter, FormatStrFormatter
INK,NOTE,GRID='#172D42','#425D72','#D9E3E9'
BLUE,ORANGE='#186AA6','#C1521B'
STYLES=(('0.1',BLUE,'o','Less smoothing  ·  0.10'),('0.3',ORANGE,'D','More smoothing  ·  0.30'))
EXAMPLE='N08P11R100'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,
    'axes.labelcolor':INK,'xtick.color':NOTE,'ytick.color':NOTE,'axes.edgecolor':GRID,
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.axisbelow':True,'axes.labelpad':8,'axes.titlepad':11,'legend.frameon':False,
    'xtick.major.size':0,'ytick.major.size':0,'xtick.major.pad':6,'ytick.major.pad':6,
    'savefig.dpi':155,'lines.solid_capstyle':'round'})

def base(title,sub):
    f,(a,b)=plt.subplots(1,2,figsize=(11.7,5.15),gridspec_kw=dict(width_ratios=[.94,1.06]))
    f.subplots_adjust(.07,.20,.97,.69,wspace=.27)
    f.text(.04,.915,title,weight='bold',size=19)
    f.text(.04,.848,sub,color=NOTE,size=11.5)
    for ax in a,b:
        ax.grid(axis='y',color=GRID,lw=.8)
    return f,a,b
def coord(ax):
    ax.set_xlim(1.42,.58)
    ax.set_xticks([1.4,1.2,1,.8,.6])
    ax.xaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    ax.axvline(1,color=NOTE,lw=1.1,ls='--',zorder=0)
    ax.set_xlabel('Whole spring x   ·   release moves right →')
def finish(f,p,note):
    f.text(.04,.037,note,color=NOTE,fontsize=10)
    f.savefig(p,facecolor='white')
    plt.close(f)
def preparation(out):
    f,a,b=base('Same pull, different handover','Eight turns   /   11 mm pitch   /   end mass 10% of wire mass   /   0.10 mm extension at rest')
    shapes=read(out/'starting_shapes.csv')
    trails=read(out/'example_paths.csv')
    centres=read(out/'central_scores.csv')
    a.set_title('Starting energy per turn',loc='left',weight='bold',size=13)
    a.set_ylim(0,16)
    a.set_yticks([0,4,8,12,16])
    a.yaxis.set_major_formatter(PercentFormatter(100,decimals=0))
    a.set_xticks(range(1,9))
    a.axvline(4.5,color=NOTE,lw=1,ls='--')
    a.set_xlabel('Turn number, moving end to fixed end')
    b.set_title('How evenly turns 4 and 5 release energy',loc='left',weight='bold',size=13)
    b.set_ylim(0,1.22)
    b.set_yticks(np.arange(0,1.1,.25),['0','0.25','0.50','0.75','1'])
    coord(b)
    keys=[]
    for i,(s,c,m,title) in enumerate(STYLES):
        subset=[r for r in shapes if r['case']==EXAMPLE and r['s']==s]
        a.bar(np.arange(1,9)+.185*(2*i-1),[100*float(r['share']) for r in subset],width=.35,color=c)
        h=next(float(r['exchange_x']) for r in centres if r['case']==EXAMPLE and r['s']==s)
        line=sorted([(float(r['whole']),float(r['balance'])) for r in trails if r['s']==s]+[(h,1)])
        b.plot(*zip(*line),color=c,lw=2.6)
        b.plot(h,1,marker=m,ms=8,color=c,mec='white')
        b.annotate(f'{h:.3f}',xy=(h,1),xytext=(h+.055*(2*i-1),1.103),
            ha='center',va='center',color=c,weight='bold',arrowprops=dict(arrowstyle='-',color=c,lw=1.15))
        keys.append(Line2D([0],[0],color=c,lw=3,marker=m,ms=7,label=title))
    f.legend(handles=keys,loc='upper right',bbox_to_anchor=(.98,.995),fontsize=10.5)
    finish(f,out/'preparation.png','Each bar shows a share of that spring’s total. At a balance of 1 both coils release equally. The dashed line at x = 1 marks half storage.')
def profiles(out):
    f,a,b=base('Equal release and accurate measurement are different questions',
          'At each whole-spring reading, average the 40 simulated springs within each preparation.')
    g=read(out/'profiles.csv')
    for ax in a,b:
        coord(ax)
    a.set_title('Mean balance of the central release rates',loc='left',weight='bold',size=12)
    a.set_ylim(0,1.04)
    a.set_yticks(np.arange(0,1.1,.25))
    b.set_title('Mean absolute error using the two coils alone',loc='left',weight='bold',size=12)
    b.set_ylim(0,.42)
    b.set_yticks(np.arange(0,.41,.1))
    styles=[STYLES[0],('0.15','#5093B5','s',''),('0.2','#52606D','^',''),('0.25','#CD8563','v',''),STYLES[1]]
    keys=[]
    for s,c,m,title in styles:
        rows=[r for r in g if r['s']==s]
        for ax,k in [(a,'balance_mean'),(b,'pair_estimate_mean')]:
            ax.plot([float(r['x']) for r in rows],[float(r[k]) for r in rows],lw=2,color=c,marker=m,ms=5)
        keys.append(Line2D([0],[0],color=c,lw=2,marker=m,ms=6,label=f'{float(s):.2f}'))
    f.legend(handles=keys,ncol=5,loc='lower right',bbox_to_anchor=(.98,.749),fontsize=10,columnspacing=1.25)
    finish(f,out/'gradient.png','Legend gives the starting smoothing. A higher balance means more even release. A smaller error means a closer estimate of the whole.')
def comparison(out):
    f,a,b=base('Predicting how far the handover moves','Each point compares the same spring at smoothing 0.10 and 0.30. The diagonal marks an exact prediction.')
    data=read(out/'change_scores.csv')
    keys=[]
    for ax,k,title in [(a,'geometry','Initial energy split'),(b,'chain','One-dimensional chain')]:
        v=np.array([-.015,.185])
        ax.fill_between(v,v-.05,v+.05,color='#EDF2F5')
        ax.plot(v,v,color=NOTE,ls='--',lw=1.2)
        ax.axhline(0,lw=1,color=NOTE)
        for fraction,c,m in [(.025,BLUE,'o'),(.1,'#0E836F','s'),(.25,'#7550A0','^'),(.4,ORANGE,'D')]:
            t=[r for r in data if float(r['mass_fraction'])==fraction]
            ax.scatter([float(r['actual']) for r in t],[float(r[k]) for r in t],s=40,marker=m,
                     color=c,edgecolors='white',linewidths=.5,zorder=3)
            if ax is a:
                keys.append(Line2D([0],[0],lw=0,color=c,marker=m,ms=7,label=f'{100*fraction:g}%'))
        ax.set_xlim(*v)
        ax.set_ylim(*v)
        ax.set_xticks([0,.05,.1,.15])
        ax.set_yticks([0,.05,.1,.15])
        ax.set_xlabel('Simulated change in x')
        ax.set_ylabel('Predicted change in x')
        ax.set_title(title,loc='left',weight='bold',size=13)
    f.legend(handles=keys,ncol=4,loc='lower right',bbox_to_anchor=(.98,.742),fontsize=10,columnspacing=1.25)
    finish(f,out/'prediction.png','Marker shape gives end mass as a fraction of wire mass. The shaded region is within 0.05. Several close pitch pairs overlap.')
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    out=p.parse_args().out
    preparation(out)
    profiles(out)
    comparison(out)
