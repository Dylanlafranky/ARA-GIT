"""Two interventions with the same two-electron counting rule."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

base=Path(__file__).resolve().parent
with (base/'partitions.csv').open(encoding='utf8') as f:
    data=[r for r in csv.DictReader(f) if r['repulsion']=='1' and r['system']=='H2']
top=[r for r in data if float(r['plane_z_a0'])==0]
bottom=[r for r in data if float(r['R_a0'])==1.4]
assert len(top)==len(bottom)==3

ink='#152B42'
muted='#425970'
teal='#006F74'
gold='#F8BF62'
paper='#FAF9F5'
fig=plt.figure(figsize=(11.4,7.55),facecolor=paper)
fig.text(.055,.934,"Two ways to change the reading in H₂",color=ink,fontsize=24,weight='bold')
fig.text(.056,.882,"Each bar adds two readings from the same electron count. The full width is 2.",color=muted,fontsize=13)
for x,c,label in [(.057,teal,'Split between sides  ·  2 × chance of one on each side'),
                  (.594,gold,'Delocalization  ·  2 × count variance')]:
    fig.add_artist(plt.Rectangle((x,.821),.017,.024,transform=fig.transFigure,color=c))
    fig.text(x+.024,.823,label,color=ink,fontsize=11.4)
for y,title,rows,names in [
    (.482,"Stretch the molecule and keep the plane in the middle",top,
     ["1.4 Bohr radii","3 Bohr radii","6 Bohr radii"]),
    (.125,"Keep the spacing at 1.4 Bohr radii and move the plane",bottom,
     ["Middle","Halfway to proton","Through proton"])]:
    fig.text(.056,y+.268,title,color=ink,fontsize=15.5,weight='bold')
    ax=fig.add_axes([.253,y,.604,.234])
    ax.set_xlim(0,2)
    ax.set_ylim(-.46,2.65)
    ax.axis('off')
    ax.text(2.22,2.5,"SUM",va='center',ha='right',fontsize=10,weight='bold',color=muted)
    for i,(r,name) in enumerate(zip(rows,names)):
        j=2-i
        s,d=float(r['pair_x']),float(r['delta'])
        ax.text(-.065,j,name,ha='right',va='center',fontsize=12,color=ink)
        ax.barh(j,2,color='#E7EAE9',height=.66)
        ax.barh(j,s,color=teal,height=.66)
        ax.barh(j,d,left=s,color=gold,height=.66)
        ax.text(s/2,j,f'{s:.3f}',ha='center',va='center',color='white',fontsize=12,weight='bold')
        if d>.25:
            ax.text(s+d/2,j,f'{d:.3f}',ha='center',va='center',color=ink,fontsize=12,weight='bold')
        else:
            ax.annotate(f'{d:.3f}',xy=(s+d/2,j),xytext=(s-.115,j),va='center',ha='right',
                        color='white',fontsize=12,weight='bold',
                        arrowprops=dict(arrowstyle='->',color='white',lw=1.4))
        ax.text(2.22,j,f'{s+d:.3f}',ha='right',va='center',color=ink,fontsize=12,weight='bold')
fig.text(.056,.060,"The sum is 2x(2 − x), where x is the mean number of electrons on the right. Each side averages one at the middle.",fontsize=11.4,color=ink)
fig.text(.056,.023,"T498    /    Ground-state calculation with fixed protons    /    Medium basis    /    Values rounded separately",fontsize=10,color=muted)
fig.savefig(base/'cuts.png',dpi=160)
