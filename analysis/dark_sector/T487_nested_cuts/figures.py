"""Two static research figures from the T487 CSVs. Pass a results folder."""
import csv
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ink='#152e41'
muted='#425d72'
grid='#d7e0e6'
dark='#365689'
vac='#137c71'
bary='#e7a33e'
plt.rcParams.update({'font.size':11,'text.color':ink,'font.family':'DejaVu Sans',
                     'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':ink})


def read(out,name):
    with (out/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def canvas(title,subtitle):
    fig=plt.figure(figsize=(11,6.2),facecolor='white')
    fig.text(.04,.926,title,size=20,weight='bold')
    fig.text(.04,.867,subtitle,size=12,color=muted)
    return fig


def save(fig,path):
    with path.open('wb') as f:
        fig.savefig(f,format='png',dpi=165)
    plt.close(fig)


def cuts(out):
    data=read(out,'handovers.csv')
    def point(z):
        return next(row for row in data if row['event']==z or str(row['z'])==z)
    fig=canvas('One matter split, four stages of expansion',
               'Fixed April ratios today. The matter branch keeps its internal proportions as its role in acceleration changes.')
    for x,colour,label in [(.04,vac,'Vacuum'),(.205,dark,'Cold dark matter'),(.454,bary,'Ordinary matter')]:
        fig.add_artist(Rectangle((x,.793),.016,.03,color=colour,transform=fig.transFigure))
        fig.text(x+.024,.796,label)
    left,width=.275,.67
    ax=fig.add_axes([left,.18,width,.55])
    ax.set_xlim(0,2)
    ax.set_ylim(-.55,5)
    ax.axis('off')
    xd=float(point('0')['x_D'])
    ax.barh(4.2,xd,.55,color=dark)
    ax.barh(4.2,2-xd,.55,left=xd,color=bary)
    ax.text(-.045,4.2,'Within matter',ha='right',va='center',weight='bold')
    ax.text(xd/2,4.2,f'Dark share   {xd/2:.2%}',color='white',va='center',ha='center',weight='bold')
    ax.text(1+xd/2,4.2,f'{1-xd/2:.2%}',color=ink,va='center',ha='center',weight='bold')
    ax.text(-.045,3.33,'Parent cut',ha='right',va='center',weight='bold')
    ax.text(0,3.33,'0',va='center',color=muted)
    ax.text(1,3.33,'1  ·  balance',ha='center',va='center',weight='bold')
    ax.text(2,3.33,'2',ha='right',va='center',color=muted)
    for i,(name,tag) in enumerate([('1','Earlier'),('acceleration','Acceleration starts'),
                                 ('inverse_phi_pair','Inverse-φ pair'),('0','Today')]):
        row=point(name)
        y=2.55-.85*i
        xp=float(row['x_P'])
        ax.text(-.045,y+.112,tag,va='center',ha='right')
        ax.text(-.045,y-.162,'z = '+format(float(row['z']),'.4f'),va='center',ha='right',size=9.3,color=muted)
        start=0
        for key,col in [('V',vac),('D',dark),('B',bary)]:
            val=float(row[key+'_accel_weight'])
            ax.barh(y,val,.54,left=start,color=col)
            start+=val
        ax.text(.035,y,format(xp,'.4f'),va='center',color='white',weight='bold')
    ax.vlines(1,-.39,3.06,color=ink,lw=1.4,linestyle=(0,(3,3)))
    fig.text(.04,.101,'Green gives the parent reading. Blue and gold divide the slowing contribution in the same ratio at every stage.',size=11)
    fig.text(.04,.049,'T487   /   Each parent bar totals 2 in acceleration weights. Density percentages use a different scale.',color=muted,size=10)
    save(fig,out/'nested_cuts.png')


def routes(out):
    rows=read(out,'two_routes.csv')
    fig=canvas('Two estimates of the same dark matter share',
               'Each point shows the estimate minus the cold dark matter share in the same fit. Bars cover the central 95%.')
    ax=fig.add_axes([.27,.25,.55,.52])
    ax.set_xlim(-3,3)
    ax.set_ylim(-.65,5.6)
    ax.set_xticks(range(-3,4),['−3','−2','−1','0','+1','+2','+3'])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(length=0,pad=7)
    ax.grid(axis='x',color=grid,linewidth=.8)
    ax.axvline(0,color=ink,lw=1.4)
    ax.set_xlabel('Difference in percentage points of the cosmic budget',labelpad=9)
    ax.text(3.24,5.9,'Mean gap',va='bottom',weight='bold',size=10)
    for i,(name,display) in enumerate([('Planck','Planck'),('Planck+lensing','Planck + lensing'),('P-ACT-LB','P-ACT-LB')]):
        y0=4.8-i*2.1
        ax.text(-3.27,y0,display,ha='right',va='center',weight='bold',size=12)
        for key,delta,col,marker in [('from_B_minus_D',.34,'#ae6013','o'),('from_V_minus_D',-.34,vac,'s')]:
            row=next(r for r in rows if r['dataset']==name and r['quantity']==key)
            lo,m,hi=[100*float(row[k]) for k in ['p025','mean','p975']]
            y=y0+delta
            ax.plot([lo,hi],[y,y],color=col,lw=2.5,solid_capstyle='round')
            ax.scatter(m,y,color=col,s=58,marker=marker,zorder=3)
            ax.text(3.24,y,f'{m:+.2f} pp',va='center',color=col,weight='bold')
    fig.text(.04,.793,'●   From ordinary matter × φ³·⁵',color='#ae6013',weight='bold')
    fig.text(.40,.793,'■   From vacuum ÷ φ²',color=vac,weight='bold')
    fig.text(.04,.057,'T487   /   Shared data in flat ΛCDM fits. P-ACT-LB combines Planck, ACT, lensing and DESI 2024.',color=muted,size=10)
    save(fig,out/'two_routes.png')


if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'results'
    cuts(folder)
    routes(folder)
