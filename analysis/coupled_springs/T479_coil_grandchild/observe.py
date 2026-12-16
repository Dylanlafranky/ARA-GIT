"""Independent event definitions. These locators take no target parent position."""
import numpy as np
from scipy.optimize import brentq

def crossing(tr,signal,func,limit,up=False,accept=None):
    """Include a downward zero on a grid sample. Ignore an initial tie."""
    if up:
        idx=np.flatnonzero((signal[:-1]<0)&(signal[1:]>=0))
    else:
        idx=np.flatnonzero((signal[:-1]>0)&(signal[1:]<=0))
    for i in idx:
        if tr.y[i] > limit+1.e-10:
            break
        a,b=tr.y[i:i+2]
        fa,fb=func(a),func(b)
        if fa*fb>0:  # A root coincident with a grid point to machine precision.
            if min(abs(fa),abs(fb))>1e-10:
                raise ArithmeticError('Root not bracketed')
            y=a if abs(fa)<abs(fb) else b
        else:
            y=brentq(func,a,b,xtol=1e-13)
        if y<=limit+1e-10 and (accept is None or accept(y)):
            return y
    return None

def trough(tr):
    y=crossing(tr,tr.dtotal,lambda t:tr.at(t)[1].sum(),np.pi,up=True)
    if y is None:
        raise ValueError('No parent turn within observation window')
    return y

def inspect(tr,stop):
    """One row per half and origin. Clip the observation by time only."""
    e0=tr.e[:,0]
    cut=tr.y<=stop
    for offset in (0,1):
        for a in range(offset,len(e0)-3,4):
            coil=slice(a,a+4)
            A,B=slice(a,a+2),slice(a+2,a+4)
            Uc=e0[coil].sum()
            diff=-tr.de[A].sum(axis=0)+tr.de[B].sum(axis=0)
            def delta(t):
                d=tr.at(t)[1]
                return d[B].sum()-d[A].sum()
            def both(t):
                d=tr.at(t)[1]
                return min(-d[A].sum(),-d[B].sum())>1e-7
            # Ignore tangencies, zeros at rest, and a permanently tied pair.
            def swap(t):
                h=min(1e-6,t/2)
                return h>0 and both(t) and delta(t-h)*delta(t+h)<0
            swaps=[crossing(tr,diff,delta,stop,up=up,accept=swap) for up in (False,True)]
            exchange=min((x for x in swaps if x is not None),default=None)
            for j,H in enumerate((A,B)):
                Uh=e0[H].sum()
                assert Uc>0 and Uh>0
                h=tr.e[H].sum(axis=0)/Uh
                i=H.start
                span=tr.axial[i+2]-tr.axial[i]
                sign=np.sign(span[0])
                row=dict(offset_turn=offset/4,coil=1+(a-offset)//4,half=1+(i-offset)//2,
                         side=j+1,start_turn=i/4,end_turn=i/4+.5,
                         Uhalf0_J=tr.U0*Uh,Ucoil0_J=tr.U0*Uc,span0_m=span[0],
                         half_max_x=2*h[cut].max(),
                         coil_max_x=2*tr.e[coil][:,cut].sum(axis=0).max()/Uc)
                def store(name,y):
                    if y is None:
                        vals=[None]*6
                    else:
                        e,_,z=tr.at(y)
                        vals=[1000*y/tr.ref,y/stop,2*e.sum(),2*e[coil].sum()/Uc,
                              2*e[H].sum()/Uh,z[i+2]-z[i]]
                    for k,v in zip(('ms','time_fraction','spring','coil','half','span_m'),vals):
                        row[name+'_'+k]=v
                for name,level in [('low',.001),('empty',.01),('high',.05)]:
                    t=crossing(tr,h-level,lambda y:tr.at(y)[0][H].sum()/Uh-level,stop)
                    store(name,t)
                def rest(y):
                    z=tr.at(y)[2]
                    return sign*(z[i+2]-z[i])
                store('pitch',crossing(tr,sign*span,rest,stop) if sign else None)
                store('swap',exchange)
                yield row

def clocks(tr,stop,a,probe):
    """Separate reading where a specified parent level is crossed. Never selects an event."""
    H=slice(a,a+2)
    coil=slice(a,a+4)
    mid=tr.at(stop/2)[0]
    end=tr.at(stop)[0]
    when=crossing(tr,2*tr.total-probe,lambda t:2*tr.at(t)[0].sum()-probe,stop)
    row=dict(trough_ms=1000*stop/tr.ref,trough_x=2*end.sum(),
             halfway_spring=2*mid.sum(),halfway_coil=2*mid[coil].sum()/tr.e[coil,0].sum(),
             halfway_half=2*mid[H].sum()/tr.e[H,0].sum(),
             probe_ms=None,probe_coil=None,probe_half=None,probe_other=None)
    if when is not None:
        e=tr.at(when)[0]
        other=slice(a+2,a+4)
        row.update(probe_ms=1000*when/tr.ref,probe_coil=2*e[coil].sum()/tr.e[coil,0].sum(),
                   probe_half=2*e[H].sum()/tr.e[H,0].sum(),
                   probe_other=2*e[other].sum()/tr.e[other,0].sum())
    return row
