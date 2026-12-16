"""A measured trajectory and its angular displacement, with all-sample context."""
from pathlib import Path
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.lines import Line2D
from wave import prev, incoming, angle, unit, advance
from diagnose import point_at

ink, sub, grid = '#132b3e', '#466176', '#ccdbe2'
past, obs, guess = '#31599c', '#007563', '#bc4b14'


def figure(out):
    local = prev.read(out/'local_degrees.csv')
    rows = [r for r in local if r['run']=='run2' and r['link']=='12']
    sample = sorted(rows,key=lambda r:float(r['arc']))[len(rows)//2]
    k = int(sample['issue'])
    t,a = prev.angles('run2')
    ids = np.arange(k-80,k+81)
    s = point_at(t,a,ids)[:,0]
    c = s[80]
    v = incoming(s[0],c)*.08/(t[k]-t[k-80])
    pred = advance(c,np.linspace(0,1,81)[:,None]*v)
    x = unit(v)
    y = np.cross(c,x)
    xy = np.stack([x,y],axis=1)
    assert (s@c>0).all() and (pred@c>0).all()
    np.testing.assert_allclose(float(sample['arc']),np.degrees(angle(pred[-1],s[-1]))[0])
    dist = np.degrees(angle(c,s))[:,0]
    timestamp = (t[ids]-t[k])*1000
    furthest = 80+np.argmax(dist[80:])
    print('Example',t[k],'s, displacement',dist[0],dist[furthest],timestamp[furthest],dist[-1])
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'axes.labelcolor':sub,
                         'xtick.color':sub,'ytick.color':sub,'font.size':11})
    fig = plt.figure(figsize=(12,6.0),dpi=135,facecolor='white')
    fig.text(.048,.92,'Two snapshots missed the bend in the path',fontsize=20,weight='bold')
    fig.text(.048,.857,f'Free run 2    /    Arms 1 and 2    /    Forecast at {t[k]:.4f} s    /    Median 80 ms arc error for this link and run',fontsize=12,color=sub)
    ax = fig.add_axes([.016,.145,.48,.645])
    ax.set_aspect('equal')
    ax.set_xlim(-1.3,1.3)
    ax.set_ylim(-1.05,1.05)
    ax.set_axis_off()
    ax.add_patch(Circle((0,0),1,fc='#f2f7fa',ec='#a3b9c6',lw=1.15))
    w = np.linspace(-np.pi/2,np.pi/2,181)
    for ph in np.radians(np.arange(-75,90,15)):
        ax.plot(np.sin(ph)*np.cos(w), np.sin(w),lw=.65,c=grid)
        ax.plot(np.cos(ph)*np.sin(w), np.full_like(w,np.sin(ph)),lw=.65,c=grid)
    for points,col,style in [(s[:81],past,'-'),(pred,guess,'--'),(s[80:],obs,'-')]:
        u = points@xy
        ax.plot(*u.T,ls=style,lw=2.8,c=col,solid_capstyle='round')
    for pos,col,glyph in [(s[0],past,'o'),(c,ink,'o'),(pred[-1],guess,'X'),(s[-1],obs,'D')]:
        ax.scatter(*(pos@xy),s=70,zorder=5,c=col,marker=glyph,ec='white',lw=1.1)
    for pos,txt,off,col,ha in [
          (s[0],'−80 ms',(-1.16,-.32),past,'left'),
          (c,'Now',(.21,.24),ink,'left'),
          (pred[-1],'Forecast',(.70,-.36),guess,'left'),
          (s[-1],'Recorded',(-.05,-.61),obs,'center')]:
        ax.annotate(txt,xy=pos@xy,xytext=off,ha=ha,fontsize=11.5,weight='bold',color=col,
                    arrowprops=dict(arrowstyle='-',color=col,lw=1.1,shrinkB=5))
    pl = fig.add_axes([.546,.238,.405,.495])
    pl.set_xlim(-82,83)
    pl.set_ylim(0,76)
    pl.set_xticks([-80,-40,0,40,80],['−80','−40','0','+40','+80'])
    pl.set_yticks([0,20,40,60],['0°','20°','40°','60°'])
    pl.set_title('Angular distance from the point marked “Now”',loc='left',weight='bold',fontsize=12,pad=14)
    pl.spines[['left','right','top']].set_visible(False)
    pl.spines['bottom'].set_color(grid)
    pl.grid(axis='y',color=grid,lw=.8)
    pl.axvline(0,lw=.95,c='#8fa2ad')
    pl.tick_params(length=0,pad=6)
    pl.set_xlabel('Time relative to the forecast (ms)',labelpad=9)
    pl.plot(timestamp[:81],dist[:81],lw=2.75,c=past)
    pl.plot(timestamp[80:],dist[80:],lw=2.75,c=obs)
    pl.plot(np.arange(81),np.degrees(angle(pred,c)),lw=2.5,ls='--',c=guess)
    pl.scatter([80,timestamp[furthest],80],[np.degrees(angle(pred[-1],c))[0],dist[furthest],dist[-1]],
               s=30,c=[guess,obs,obs],zorder=3)
    pl.text(74,66,f'{np.degrees(angle(pred[-1],c))[0]:.1f}°',color=guess,ha='right',weight='bold',va='bottom')
    pl.annotate(f'{dist[furthest]:.1f}°',xy=(timestamp[furthest],dist[furthest]),xytext=(44,22),
                color=obs,weight='bold',ha='center',arrowprops=dict(arrowstyle='-',color=obs))
    pl.text(81,12,f'{dist[-1]:.1f}°',ha='right',color=obs,weight='bold')
    leg = [Line2D([0],[0],color=past,lw=3,label='Before the forecast'),
           Line2D([0],[0],color=obs,lw=3,label='Measured next 80 ms'),
           Line2D([0],[0],color=guess,lw=2.75,ls='--',label='Constant angular speed along the last arc')]
    fig.legend(handles=leg,ncol=3,loc='lower center',bbox_to_anchor=(.50,.022),frameon=False,fontsize=11.5)
    fig.savefig(out/'turn.png')
    plt.close(fig)


if __name__=='__main__':
    figure(Path(sys.argv[1]))
