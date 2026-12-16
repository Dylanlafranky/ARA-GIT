"""Median paired shape mismatch over the two free comparison runs."""
from score_halves import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


def plot(out):
    rows=[r for r in prev.read(out/'cycles.csv') if r['run'] in FREE]
    r=sorted(rows,key=lambda r:float(r['mirror_shape']))[len(rows)//2]
    t,a=prev.angles(r['run'])
    p,l,c,k,h=[int(r[s]) for s in ('prior','left','turn','issue','right')]
    y=np.degrees(a[:,int(r['arm'])-1])
    m=(t-t[c])*1000
    A,B,C,D='#315ba7','#007761','#9c501a','#182e40'
    text,gray='#455b6b','#cfdae0'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11.5,'text.color':D,
                         'axes.labelcolor':text,'xtick.color':text,'ytick.color':text})
    fig=plt.figure(figsize=(12,5.95),dpi=136,facecolor='white')
    fig.text(.055,.91,'One angle wave, two different durations',fontsize=21,weight='bold')
    fig.text(.055,.842,f'Free run 2    /    Arm 2    /    Trough at {t[c]:.4f} s    /    Median shape error among 397 cycles',color=text)
    ax=fig.add_axes([.07,.215,.50,.495])
    bx=fig.add_axes([.695,.215,.265,.495])
    for chart in (ax,bx):
        chart.spines[['top','right','left']].set_visible(False)
        chart.spines['bottom'].set_color(gray)
        chart.tick_params(length=0,pad=6)
        chart.grid(axis='y',color=gray,lw=.85)
        chart.set_axisbelow(True)
    ax.set_title('Recorded angle relative to hanging',weight='bold',loc='left',fontsize=13,pad=13)
    ax.set(xlim=(-835,835),ylim=(-14.8,15.7))
    ax.set_yticks([-10,0,10],['−10°','0°','10°'])
    ax.set_xticks([-758,-400,0,400,758],['−758','−400','0','+400','+758'])
    ax.set_xlabel('Time from the trough (ms)',labelpad=9)
    ax.axvline(0,color=gray,lw=1)
    ax.plot(m[l:c+1],y[l:c+1],color=A,lw=3)
    ax.plot(m[c:h+1],y[c:h+1],color=B,lw=3)
    ax.plot(-m[l:c+1],y[l:c+1],color=C,lw=2,ls=(0,(4,3)))
    ax.scatter([m[l],m[c],m[h]],[y[l],y[c],y[h]],c=[A,D,B],s=60,zorder=5,edgecolors='white')
    ax.scatter(-m[l],y[l],c=C,marker='X',s=70,zorder=5)
    ax.text(-780,12.5,f'A   ·   {-m[l]:.0f} ms',color=A,fontsize=11.5,weight='bold')
    ax.text(m[h]-10,12.5,f'B   ·   {m[h]:.0f} ms',ha='right',color=B,fontsize=11.5,weight='bold')
    ax.annotate('Trough',xy=(0,y[c]),xytext=(-165,-12.9),ha='right',weight='bold',
                arrowprops=dict(arrowstyle='-',color=D,shrinkB=6))
    ax.text((m[h]-m[l])/2,3.3,f'{-m[l]-m[h]:.0f} ms',ha='center',color=C,fontsize=11)
    ax.annotate('',xy=(m[h],6.1),xytext=(-m[l],6.1),arrowprops=dict(arrowstyle='<->',color=C,lw=1.2))
    bx.set_title('From trough to peak',loc='left',weight='bold',fontsize=13,pad=13)
    bx.set(xlim=(-.02,1.02),ylim=(-.05,1.07))
    bx.set_xticks([0,.5,1],['0%','50%','100%'])
    bx.set_yticks([0,.5,1],['0%','50%','100%'])
    bx.set_xlabel('Share of each half’s duration',labelpad=9)
    bx.set_ylabel('Share of its own height',labelpad=7)
    x1=m[l:c+1]/m[l]
    x2=m[c:h+1]/m[h]
    y1=(y[l:c+1]-y[c])/(y[l]-y[c])
    y2=(y[c:h+1]-y[c])/(y[h]-y[c])
    bx.plot(x2,y2,lw=3,color=B)
    bx.plot(x1,y1,lw=2.7,color=A,ls=(0,(4,2)))
    bx.text(.045,.84,'A reversed',color=A,weight='bold',transform=bx.transAxes)
    bx.text(.96,.09,'B rising',color=B,weight='bold',ha='right',transform=bx.transAxes)
    handles=[Line2D([],[],lw=3,color=A,label='Phase A   /   falling'),
             Line2D([],[],lw=3,color=B,label='Phase B   /   rising'),
             Line2D([],[],lw=2,color=C,ls='--',label='Mirror with the original duration and height')]
    fig.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,.014),frameon=False,ncol=3)
    fig.savefig(out/'halves.png')
    plt.close(fig)
    print('Example',r['run'],r['arm'],r['seq'],r['mirror_shape'],r['mirror_ms'])


if __name__=='__main__':
    plot(Path(sys.argv[1]))
