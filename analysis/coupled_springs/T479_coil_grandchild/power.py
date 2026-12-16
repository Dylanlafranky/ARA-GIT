"""T479B. Direct section power and an independent regional energy balance."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
from argparse import ArgumentParser
import csv, time
import numpy as np
from scipy.optimize import minimize_scalar
from mechanics import solve, Trace, TIP, element
from observe import trough, inspect
from predict_power import read_power
from simulate import SPECS, Table

def flux_basis(tr,cut,cap):
    m=tr.m
    ne=m.n*m.mesh
    # Recover nodal rotations from the rotation differences in strain rows
    # 1..3. The final node is clamped, fixing the integration constant.
    B,M=(np.array(x) for x in zip(*(element(d) for d in np.diff(m.xyz,axis=0))))
    idx=tr.k
    amp=m.tip[idx]*np.exp(-.5*(.1*tr.r)**2)/m.freq[idx]**2
    amp *= -TIP/(m.tip[idx]@amp)
    S=m.strain[:,:,idx]*amp
    drot=np.linalg.solve(B[:,1:4,9:],S[:,1:4])
    rot=np.zeros_like(tr.vertices)
    rot[:-1]=-np.cumsum(drot[::-1],axis=0)[::-1]
    q=np.concatenate([tr.vertices,rot],axis=1)
    check=B[:,:,:6]@q[:-1]+B[:,:,6:]@q[1:]
    checkerr=np.linalg.norm(check-S)/np.linalg.norm(S)
    assert checkerr<1e-6
    # End action applied to elements [0,cut). S_amplitudes include modal weights.
    reaction=B[cut-1,:,6:].T@S[cut-1] - (M[cut-1]@q[cut])*(tr.r*tr.ref)**2
    flux=q[cut].T@reaction/tr.U0
    # Independent d(T+U)/dy on the moving-side subdomain, split node inertia.
    local=np.zeros((cut+1,6,6))
    local[:-1]+=M[:cut]
    local[1:]+=M[:cut]
    local[0,2,2]+=m.mwire*cap
    vec=q[:cut+1].reshape(-1,len(idx))
    T=vec.T@(local@q[:cut+1]).reshape(vec.shape)*tr.ref**2/tr.U0
    Sleft=S[:cut].reshape(-1,len(idx))
    U=Sleft.T@Sleft/tr.U0
    return flux,U-T*tr.r**2,checkerr

def peak(tr,end,j,cap,steps,log=None):
    a=2*(j-1)
    cut=j*tr.m.mesh//2
    left=slice(a,a+2)
    right=slice(a+2,a+4)
    coil=slice(a,a+4)
    F,D,err=flux_basis(tr,cut,cap)
    def curves(grid):
        arg=tr.r[:,None]*grid
        c=np.cos(arg)
        dc=-tr.r[:,None]*np.sin(arg)
        return [np.sum(dc*(matrix@c),axis=0) for matrix in (F,D)]
    def value(y):
        return float((-tr.r*np.sin(tr.r*y))@F@np.cos(tr.r*y))
    grid=np.linspace(0,end,steps+1)
    p,d=curves(grid)
    peakid=np.argmax(abs(p))
    y=grid[peakid]
    if peakid not in (0,steps):
        fit=minimize_scalar(lambda s:-abs(value(s)),bounds=(grid[peakid-1],grid[peakid+1]),
                            method='bounded',options={'xatol':1e-13})
        assert fit.success
        y=fit.x
    e,_,_=tr.at(y)
    z=value(y)
    def local_x(q,span):
        return 2*q[span].sum()/tr.e[span,0].sum()
    unit=tr.U0*tr.ref
    if log is not None:
        sub=np.linspace(0,end,257)
        power,via_balance=curves(sub)
        for t,v,b in zip(sub,power,via_balance):
            q,_,_=tr.at(t)
            log.add(dict(case=log.case,t_ms=1000*t/tr.ref,spring=2*q.sum(),
                         coil=local_x(q,coil),first=local_x(q,left),second=local_x(q,right),
                         power_W=v*unit,regional_balance_W=b*unit))
    return dict(peak_ms=y*1000/tr.ref,peak_fraction=y/end,at_limit=peakid in (0,steps),
                peak_W=z*unit,peak_spring=2*e.sum(),peak_coil=local_x(e,coil),
                peak_first=local_x(e,left),peak_second=local_x(e,right),
                balance_error=max(np.max(abs(p-d)),abs(z-curves([y])[1][0])),
                energy_error=tr.err,rotation_check=err,initial_J=tr.U0,wref=tr.ref,
                trough_ms=end*1000/tr.ref)

def run(out,mesh,subset):
    start=time.perf_counter()
    modes,steps=SPECS[mesh]
    table=Table(out/f'power{mesh}.csv')
    log=Table(out/'power_paths.csv') if mesh==96 else None
    count=0
    for r in read_power(out):
        if subset and r['case'] not in subset:
            continue
        n=int(r['turns'])
        j=int(r['half'])
        cap=float(r['mass_ratio'])
        tr=Trace(solve(n,float(r['pitch_mm']),cap,mesh,modes),.10,steps)
        end=trough(tr)
        if log:
            log.case=r['case']
        event=peak(tr,end,j,cap,steps,log)
        row=next(x for x in inspect(tr,end) if x['half']==j and x['offset_turn']==0)
        table.add(dict(**r,**event,empty_ms=row['empty_ms'],empty_spring=row['empty_spring'],
                       empty_coil=row['empty_coil']))
        count+=1
        if count%6==0:
            print(mesh,count,'complete',round(time.perf_counter()-start,1),'s',flush=True)
    table.close()
    if log:
        log.close()
if __name__=='__main__':
    ap=ArgumentParser()
    ap.add_argument('output',type=Path)
    ap.add_argument('mesh',type=int,nargs='+',choices=SPECS)
    ap.add_argument('--cases',nargs='+')
    args=ap.parse_args()
    for level in args.mesh:
        run(args.output,level,args.cases)
