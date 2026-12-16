"""Static study figure. Rebuild directly from the T483 scored forecasts."""
from predict import *
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.lines import Line2D
INK='#172D42'
GRAY='#496173'
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':INK,
    'axes.labelcolor':INK,'xtick.color':GRAY,'ytick.color':INK,'axes.edgecolor':'#DFE6EB',
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
    'axes.titlepad':15,'axes.axisbelow':True,'xtick.major.size':0,'ytick.major.size':0,
    'xtick.major.pad':7,'ytick.major.pad':11})
def plot(out):
    d=json.loads((out/'summary.json').read_text())['online']
    f,axes=plt.subplots(1,2,figsize=(11.4,5.35))
    f.subplots_adjust(left=.20,bottom=.235,top=.69,right=.97,wspace=.16)
    f.text(.036,.913,'What did the other arms tell us?',fontsize=19,weight='bold')
    f.text(.036,.844,'255 free half-swings  /  Average absolute error  /  Smaller is better',color=GRAY,fontsize=12)
    f.text(.036,.079,'The two forecasts ask different questions. The clock estimates seconds until peak speed. The phase estimate places',fontsize=10.5,color=GRAY)
    f.text(.036,.032,'that peak between the next two turns. The last row uses the previous swing for time and the halfway point for phase.',fontsize=10.5,color=GRAY)
    labels=['Arm 1 alone','Add arm 2','Add arm 3','Phase angles only','Simple reference']
    colors=['#738B9F','#4276A7','#007967','#97643B','#9FAEB9']
    for i,(ax,target,scale,title) in enumerate(zip(axes,('delay','phase'),(1000,100),
                     ('Time until peak  ·  ms','Position in swing  ·  % of duration'))):
        keys=['self','one','both','phase_only','midpoint' if i else 'clock']
        vals=[scale*d['free'][target][k]['mae'] for k in keys]
        ax.barh(np.arange(5),vals,height=.53,color=colors)
        ax.set_yticks(range(5),labels if not i else ['']*5)
        ax.set_ylim(4.5,-.5)
        ax.set_xlim(0,345 if not i else 21)
        ax.set_xticks([0,100,200,300] if not i else [0,5,10,15,20])
        ax.set_title(title,fontsize=12.5,weight='bold',loc='left')
        ax.grid(axis='x',color='#DFE6EB',lw=.8)
        for j,v in enumerate(vals):
            ax.annotate(f'{v:.1f}' if i else f'{v:.0f}',(v,j),xytext=(6,0),textcoords='offset points',
                        va='center',weight='bold' if j==2 else 'normal')
    f.savefig(out/'pendulum.png',dpi=155,facecolor='white')
    plt.close(f)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    plot(p.parse_args().out)
