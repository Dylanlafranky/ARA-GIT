"""T479B follow-up. Read the eight-turn wire at a fixed time and along each turn.
Run with no arguments for the report or --plot for the accompanying space-time plot.
No original study output is modified.
"""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import minimize_scalar

DIR=Path(__file__).resolve().parent
STUDY=DIR.parent/'analysis/coupled_springs/T479_coil_grandchild'
sys.path.insert(0,str(STUDY))
from power import solve, Trace, SPECS, flux_basis, trough
from observe import inspect

FRAME=147.282051282051
FRACTION=FRAME/256

def analyse(mesh):
    with (STUDY/f'results/power{mesh}.csv').open(encoding='utf8') as f:
        case=next(row for row in csv.DictReader(f) if row['case']=='N08P15M005')
    count,steps=SPECS[mesh]
    modes=solve(8,15,.05,mesh,count)
    tr=Trace(modes,.1,steps)
    end=trough(tr)
    T=end/tr.ref*1000
    time=np.linspace(0,T,8193)
    r=tr.r
    w=r*tr.ref
    # Linear axial displacement at wire nodes. Average within each turn,
    # with half weight at each boundary for the uniform circular wire.
    z=tr.vertices[:,2]
    avg=((z[:-1]+z[1:])*.5).reshape(8,mesh,-1).mean(axis=1)
    mid=z[mesh//2::mesh]
    gram=tr.gram.reshape(8,4,len(w),len(w)).sum(axis=1)
    power,_,_=flux_basis(tr,9*mesh//2,.05)
    def kinematics(t):
        angle=w*t*.001
        c=np.cos(angle)
        return c,-w*np.sin(angle),-w**2*c
    def at(t):
        c,v,a=kinematics(t)
        u=gram@c
        loss=-2e6*tr.U0*(u@v)
        return dict(ms=t,spring=2*(u@c).sum(),release=loss.sum(),
                    flow=1e6*tr.U0*(v@power@c),per_turn=loss,
                    speed=1e3*(avg@v),accel=avg@a,mid_speed=1e3*(mid@v),
                    tip=1e3*(z[0]@v))
    theta=w[:,None]*time*.001
    pos=np.cos(theta)
    vel=-w[:,None]*np.sin(theta)
    rates=np.array([-2e6*tr.U0*np.sum((g@pos)*vel,axis=0) for g in gram])
    axial=1e3*(avg@vel)
    point=1e3*(mid@vel)
    flow=1e6*tr.U0*np.sum(vel*(power@pos),axis=0)
    # Reconstruct whole-spring loss directly from mode energies.
    direct=tr.modal @ (np.sin(2*theta)*w[:,None])*1e6
    assert np.max(abs(direct-rates.sum(axis=0)))<1.e-4
    def when(arr,key,i=None,absolute=False):
        idx=np.argmax(abs(arr) if absolute else arr)
        if idx in (0,len(time)-1):
            return time[idx]
        def cost(t):
            score=at(t)[key]
            if i is not None:
                score=score[i]
            return -abs(score) if absolute else -score
        return minimize_scalar(cost,method='bounded',bounds=(time[idx-1],time[idx+1]),
                               options={'xatol':1e-11}).x
    events={'release':when(rates.sum(axis=0),'release'),'flow':when(flow,'flow',absolute=True)}
    for key,arr in [('per_turn',rates),('speed',axial),('mid_speed',point)]:
        events[key]=np.array([when(x,key,i,key!='per_turn') for i,x in enumerate(arr)])
    # Follow-up noticed after looking at coil 4. All first halves, original origin.
    halves=[r for r in inspect(tr,end) if r['offset_turn']==0 and r['side']==1]
    for name in ('empty','low','high'):
        events[name]=np.array([row[name+'_ms'] if row[name+'_ms'] is not None else np.nan for row in halves])
    beta=end*FRACTION*r
    sections=np.array([(-w*np.sin(beta))@flux_basis(tr,i*mesh//2,.05)[0]@np.cos(beta)*tr.U0*1e6
                       for i in range(1,16)])
    print('Signed power in µW every 1/2 turn at selected time',np.round(sections,2))
    assert abs(T-float(case['trough_ms']))<1.e-6
    assert abs(events['flow']-float(case['peak_ms']))<1.e-5
    assert abs(at(events['flow'])['flow']*1e-6-float(case['peak_W']))<1.e-10
    return T,time,rates,axial,events,at

def plot(T,time,rates,axial,events,at):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.ticker import MaxNLocator
    fig,axes=plt.subplots(2,1,figsize=(10,6.5))
    fig.subplots_adjust(left=.085,right=.84,top=.80,bottom=.14,hspace=.43)
    ink='#142f41'
    fig.text(.085,.936,'The release wave moves ahead of the fastest coils',weight='bold',fontsize=17,color=ink)
    fig.text(.085,.88,'Eight turns   /   15 mm pitch   /   End mass 5% of wire mass   /   First release',fontsize=11,color=ink)
    curr=T*FRACTION
    for i,(ax,field,header,key,colors) in enumerate(zip(axes,(rates,np.abs(axial)),
            ('Elastic energy released per second (µW)','Speed along the spring (mm/s)'),
            ('per_turn','speed'),(('#47558c','#f6f7f5','#fbc371','#a13812'),('#f6f7f5','#70c3c2','#167a86','#103e5d')))):
        lo,hi=field.min(),field.max()
        if i==0:
            cmap=LinearSegmentedColormap.from_list('rate',list(zip([0,-lo/(hi-lo),.49,1],colors)),N=512)
        else:
            cmap=LinearSegmentedColormap.from_list('motion',colors,N=512)
        im=ax.imshow(field,aspect='auto',extent=[-time[1]/2,T+time[1]/2,8.5,.5],
                cmap=cmap,interpolation='nearest',vmin=lo,vmax=hi)
        ax.set_yticks(range(1,9))
        ax.set_ylabel('Coil',color=ink)
        ax.set_title(header,loc='left',color=ink,fontsize=12,weight='bold',pad=9)
        ax.set_xlim(0,T)
        ax.tick_params(length=0,colors=ink,labelsize=10)
        ax.axvline(curr,color='white',lw=2.5)
        ax.axvline(curr,color=ink,lw=1.1,ls='--')
        ax.text(curr,1.045,f'{curr:.3f} ms',ha='center',transform=ax.get_xaxis_transform(),color=ink,fontsize=10)
        for j,t in enumerate(events[key]):
            if t<T:
                ax.scatter(t,j+1,c=ink,edgecolors='white',lw=.9,s=27)
        for sp in ax.spines.values():
            sp.set_visible(False)
        box=ax.get_position()
        cb=fig.colorbar(im,cax=fig.add_axes([.865,box.y0,.017,box.height]))
        cb.locator=MaxNLocator(nbins=4)
        cb.update_ticks()
        cb.ax.tick_params(labelsize=9,length=0,colors=ink)
        cb.outline.set_visible(False)
    axes[1].set_xlabel('Time since release (ms)',color=ink)
    fig.text(.085,.028,'Dots mark each coil’s peak within the release. Coils 7 and 8 were still speeding up at the end.',fontsize=10,color=ink)
    fig.savefig(DIR/'ARA_SPRING_MOTION_2026-12-14.png',dpi=160)
    plt.close(fig)

if __name__=='__main__':
    coarse=analyse(48)
    fine=analyse(96)
    T,time,rates,axial,events,at=fine
    print('Mesh comparison in ms')
    for k,y in events.items():
        print(k,np.nanmax(abs(y-coarse[-2][k])))
    np.set_printoptions(precision=5,suppress=True)
    print('First release duration in ms',T)
    print('Peak times',events)
    for key in ('low','empty','high'):
        print('Next half threshold minus preceding coil speed peak, ms',key,events[key][1:]-events['speed'][:-1])
    for t in (T*FRACTION,events['release'],events['flow'],events['speed'][3]):
        print(at(t))
    print('Speed at each turn’s peak, mm/s',[round(float(at(t)['speed'][j]),4) for j,t in enumerate(events['speed'])])
    print('Energy release rate at each turn’s peak, µW',[round(float(at(t)['per_turn'][j]),4) for j,t in enumerate(events['per_turn'])])
    if '--plot' in sys.argv:
        plot(*fine)
