"""Static figure comparing the two releases of the same uniform spring."""
from prepare import *
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
INK='#172D42'
GRAY='#496173'
BLUE='#1E6AA5'
RUST='#BC521D'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,
    'axes.labelcolor':INK,'xtick.color':GRAY,'ytick.color':INK,'axes.edgecolor':'#DFE6EB',
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.titlepad':11,'axes.axisbelow':True,'xtick.major.size':0,'ytick.major.size':0,
    'xtick.major.pad':6,'ytick.major.pad':6})
def plot(out):
    records=read(out/'paths.csv')
    f,axes=plt.subplots(1,2,figsize=(11.4,5.35))
    f.subplots_adjust(left=.075,bottom=.232,top=.685,right=.965,wspace=.155)
    f.text(.036,.91,'Nearly the same position, different release rates',fontsize=17.5,weight='bold')
    f.text(.036,.838,'Eight-turn simulation  /  Same wire and pull  /  Each half starts with 50% of the elastic energy',color=GRAY,fontsize=11)
    for i,(case,ax) in enumerate(zip(('held_outer','held_inner'),axes)):
        p=[r for r in records if r['case']==case]
        e=next(r for r in read(out/'releases_96.csv') if r['case']==case and float(r['window_ms'])==0)
        x,y=float(e['x']),float(e['power_uW'])
        z=[float(r['x']) for r in p]
        for ch,c,style in [('4',BLUE,'-'),('5',RUST,'--')]:
            ax.plot(z,[float(r['loss'+ch+'_uW']) for r in p],linestyle=style,color=c,lw=2.1)
        ax.axvline(1,color='#8392A0',ls=':',lw=1.4)
        ax.plot(x,y,'o',ms=8,color=INK,mec='white')
        ax.annotate(f'x = {x:.3f}\n{y:.1f} µW each',xy=(x,y),
                    xytext=(.835,y+42),ha='left',va='center',color=INK,fontsize=10,
                    arrowprops=dict(arrowstyle='-',color=INK,lw=1))
        ax.set_ylim(-28,151)
        ax.set_yticks([-20,0,30,60,90,120])
        ax.set_xlim(1.37,.56)
        ax.set_xticks([1.3,1.2,1.1,1.,.9,.8,.7,.6])
        ax.grid(axis='y',color='#DFE6EB',lw=.8)
        ax.set_title(('More stored near the ends','More stored near the centre')[i],fontsize=12.5,weight='bold',loc='left')
        ax.set_xlabel('Whole spring x   ·   release moves right →',labelpad=8)
    axes[0].set_ylabel('Elastic energy released per second (µW)',labelpad=9,fontsize=10)
    f.legend(handles=[Line2D([],[],color=BLUE,lw=2.5,label='Turn 4'),Line2D([],[],color=RUST,ls='--',lw=2.5,label='Turn 5')],
             loc='upper right',bbox_to_anchor=(.975,.985),ncol=2,frameon=False)
    f.text(.036,.041,'The dot marks the strongest positive change of lead. The dotted line at x = 1 marks half the starting elastic energy.',fontsize=10.5,color=GRAY)
    f.savefig(out/'spring.png',dpi=155,facecolor='white')
    plt.close(f)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    plot(p.parse_args().out)
