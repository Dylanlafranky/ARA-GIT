"""Follow-up, after seeing the centred T498 results. Shift a sharp plane.

For a two-electron state, count P(0), P(1), P(2) to the right, then compare
the sum of the paired coordinate and the delocalization index to 2*x*(2-x).
The identity follows from the count distribution. Physics determines the split.
"""
from pair import matrices,ground,core,opposite,rule
from electronic import save,BASE
import csv
import numpy as np
from scipy.special import ndtr


def both_right(a,b,rho):
    # Integral of the bivariate normal density with respect to correlation.
    # Here a,b are standardized means above threshold. This version integrates
    # directly in rho, unlike opposite() which uses the angular variable.
    j,w=rule(32)
    s=0.
    for z,weight in zip(j,w):
        t=rho*(1+z)/2
        u=1-t*t
        s+=weight*np.exp(-.5*(a*a+b*b-2*t*a*b)/u)/np.sqrt(u)
    return ndtr(a)*ndtr(b)+rho*s/(4*np.pi)


def scan(R,level,repulsion):
    A,group,M,_=matrices(R,level)
    _,vec,_=ground(M,repulsion)
    # Magnitudes 0, 1/4 and 1/2 of R. For H- use 0, 0.5 and 1 a0.
    offsets=np.array([0.,.25,.5])*(R if R else 2.)
    results=np.zeros((len(offsets),4))
    for B in group:
        O,_,x,y,v,w,h=core(A,B)
        wt=O*vec[:,None]*vec[None,:]
        # Full inversion projection on the bra. All operators are symmetric
        # in the electron labels. At zero offset odd terms cancel exactly.
        rho=h/np.sqrt(v*w)
        for i,t in enumerate(offsets):
            for sign in ([1.,-1.] if R else [1.]):
                a,b=sign*x-t,sign*y-t
                u,z=a/np.sqrt(v),b/np.sqrt(w)
                avg=lambda f:np.sum(wt*f)/(2 if R else 1)
                results[i]+=np.array([avg(both_right(-u,-z,rho)),
                                      avg(opposite(a,b,v,w,h,16)),
                                      avg(both_right(u,z,rho)),
                                      avg((ndtr(u)+ndtr(z))/2)])
    rows=[]
    for t,(p0,p1,p2,p) in zip(offsets,results):
        assert abs(p0+p1+p2-1)<1e-7 and min(p0,p1,p2)>=-1e-9
        x=2*p
        assert abs(x-p1-2*p2)<1e-8
        delta=2*(p0*x*x+p1*(1-x)**2+p2*(2-x)**2)
        pair=2*p1
        h2=x*(2-x)
        assert abs(pair+delta-2*h2)<1e-7
        if t==0:
            assert abs(x-1)<1e-7
        rows.append(dict(system='H2' if R else 'H-',R_a0=R,level=level,
                    repulsion=repulsion,plane_z_a0=t,p0=p0,p1=p1,p2=p2,
                    x=x,h_squared=h2,pair_x=pair,delta=delta,
                    total=pair+delta,total_from_curve=2*h2,excess_over_independent=pair-h2))
    return rows


def main():
    with (BASE/'two_electron_states.csv').open(encoding='utf-8') as f:
        ref=list(csv.DictReader(f))
    out=[]
    for r in (0.,1.4,3.,6.):
        for rep in (1,0):
            rows=scan(r,1,rep)
            same=next((x for x in ref if x['level']=='1' and float(x['R_a0'])==r
                       and int(x['repulsion'])==rep and x['q']=='16'),None)
            if same:
                assert abs(rows[0]['pair_x']-float(same['pair_x']))<1e-7
            out+=rows
            print(r,rep,[(round(d['x'],5),round(d['pair_x'],5),round(d['delta'],5))
                         for d in rows],flush=True)
    save('partitions.csv',out)


if __name__=='__main__':
    main()
