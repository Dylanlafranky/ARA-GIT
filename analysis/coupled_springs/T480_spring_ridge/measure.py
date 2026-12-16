"""T480. Locate events by speed, local energies or rates independently of any ridge score."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import argparse,math,sys,time,json
from pathlib import Path
from plan import ROOT,PREV,save,sha,verify
sys.path.insert(0,str(PREV))
import numpy as np
import scipy
from scipy.optimize import brentq,minimize_scalar
from mechanics import solve,Trace,element,TIP
from observe import trough

SPECS={48:(96,4096),96:(128,8192),192:(160,16384)}
SOURCE='N08P15M005'

def signed_zero(times,signal,fn,all_roots=False):
    # Strict downward passage, ignoring an initial tie.
    ids=np.flatnonzero((signal[:-1]>0)&(signal[1:]<=0))
    ans=[]
    for i in ids:
        a,b=times[i:i+2]
        v,w=fn(a),fn(b)
        if v*w>0:
            if min(abs(v),abs(w))>1e-10:
                raise ValueError('No root in sampled bracket')
            x=a if abs(v)<abs(w) else b
        else:
            x=brentq(fn,a,b,xtol=1.e-13)
        if not all_roots:
            return x
        ans.append(x)
    return ans if all_roots else None

def boundary_coefficients(m,tr,width):
    # z force acting on each coil at each boundary, including the fraction
    # of the boundary inertia belonging to the element on this side.
    k=tr.k
    omega=m.freq[k]
    amp=m.tip[k]*np.exp(-.5*(omega*width/m.ref)**2)/omega**2
    amp*=-TIP/(m.tip[k]@amp)
    f=np.empty((m.n,2,len(k)))
    for i in range(m.n):
        for side in [0,1]:
            node=(i+side)*m.mesh
            e=node-side
            B,M=element(m.xyz[e+1]-m.xyz[e])
            elastic=(B[:,6*side+2]@m.strain[e][:,k])*amp
            inertia=-M[2,2]*omega**2*tr.vertices[node,2]
            f[i,side]=(elastic+inertia)/(TIP/m.compliance)
    return f

def measure(key,m,width,steps,record):
    n=m.n
    tr=Trace(m,width,steps)
    end=trough(tr)
    tau=math.sqrt(m.compliance*m.mwire)/n
    scale=tau*m.ref
    stop=end/scale  # all times below in units of tau
    r=tr.r*scale
    t=np.linspace(0,stop,steps+1)
    c=np.cos(r[:,None]*t)
    dc=-r[:,None]*np.sin(r[:,None]*t)
    G=tr.gram.reshape(n,2,2,len(r),len(r)).sum(axis=2)
    C=G.sum(axis=1)
    u0=C.sum(axis=(1,2))
    h0=G.sum(axis=(2,3))
    energy=np.empty((n,2,len(t)))
    rate=np.empty((n,len(t)))
    for i in range(n):
        a,b=G[i,0]@c,G[i,1]@c
        energy[i,0]=(c*a).sum(axis=0)
        energy[i,1]=(c*b).sum(axis=0)
        rate[i]=-2*(dc*(a+b)).sum(axis=0)
    u=energy.sum(axis=1)
    x=2*u.sum(axis=0)
    z=tr.vertices[:,2]
    avg=((z[:-1]+z[1:])*.5).reshape(n,m.mesh,-1).mean(axis=1)
    mid=z[m.mesh//2::m.mesh]
    f=boundary_coefficients(m,tr,width)
    # Compare the sum of the independently assembled axial end actions with ma.
    residual=f.sum(axis=1)+avg*(r*r)*(n/TIP)
    force_err=float(np.max(abs(residual@c)))
    assert force_err<1e-5 and tr.err<1e-5,(key,force_err,tr.err)

    def X(y):
        return 2*tr.wave(y*scale)
    ridge=signed_zero(t,x-1,lambda y:X(y)-1)
    def vpeak(row):
        speeds=np.abs(row@dc)
        j=int(np.argmax(speeds))
        if j==0 or j==steps:
            return None
        fit=minimize_scalar(lambda y:-abs(row@(r*np.sin(y*r))),
            bounds=(t[j-1],t[j+1]),method='bounded',options={'xatol':1.e-13})
        assert fit.success
        return float(fit.x)
    def down(i,h,level):
        def difference(y):
            a=np.cos(y*r)
            return (a@G[i,h]@a)/h0[i,h]-level
        return signed_zero(t,energy[i,h]/h0[i,h]-level,difference)
    def own_rate(i,y):
        a=np.cos(r*y)
        return float(2*(r*np.sin(r*y))@C[i]@a)
    def region(g,y):
        if y is None:
            return None
        a=np.cos(r*y)
        return 2*(a@g@a)/g.sum()
    def exchange(i):
        def diff(y):
            return own_rate(i,y)-own_rate(i+1,y)
        roots=signed_zero(t,rate[i]-rate[i+1],diff,all_roots=True)
        roots=[v for v in roots if min(own_rate(i,v),own_rate(i+1,v))>1.e-7*scale
               and diff(v-1.e-7)>0 and diff(v+1.e-7)<0]
        if not roots:
            return None,None,None,0
        best=max(roots,key=lambda v:own_rate(i,v))
        return best,roots[0],own_rate(i,best)*tr.U0/tau*1e6,len(roots)

    # No filtering or global peak needed for the streaming alert. Each sample
    # becomes available only at its own time. No previous sample is backdated.
    online_t=np.arange(0,stop,.01)
    samples=np.abs(avg@(-r[:,None]*np.sin(r[:,None]*online_t)))*(n/TIP)
    def alert(i):
        for j in range(2,len(online_t)):
            a,b,d=samples[i,j-2:j+1]
            if a<b and d<b and b>=.5:
                return online_t[j]
        return None

    H=[down(j,0,.01) for j in range(n)]
    base=dict(case=key,turns=n,pitch=int(key[4:6]),load=int(key[7:]),width=width,
              tau_ms=tau*1000,end_tau=stop,ridge_tau=ridge,end_x=x[-1],
              clock_x=X(n/2) if n/2<=stop else None,half_time_x=X(stop/2),
              energy_err=tr.err,force_err=force_err)
    pairs=[]
    for i in range(n-1):
        v=vpeak(avg[i])
        h=H[i+1]
        b,b1,micro,num=exchange(i)
        row=dict(**base,coil=i+1,central=int(i+1==n//2),V=v,H=h,
                 same=H[i],second=down(i+1,1,.01),L05=down(i+1,0,.05),
                 L001=down(i+1,0,.001),point=vpeak(mid[i]),alert=alert(i),
                 B=b,first=b1,common_uW=micro,n_exchange=num)
        for k,y in [('V',v),('H',h),('B',b),('first',b1)]:
            row[k+'_spring']=None if y is None else X(y)
            row[k+'_pair']=region(C[i]+C[i+1],y)
            row[k+'_next']=region(C[i+1],y)
            row[k+'_next_half']=region(G[i+1,0],y)
            if k in ('V','H'):
                left,right=(f[i]@np.cos(r*y)) if y is not None else (None,None)
                row[k+'_L'],row[k+'_R']=left,right
                denom=abs(left)+abs(right) if y is not None else 0
                row[k+'_imbalance']=abs(left+right)/denom if denom else None
                row[k+'_net']=abs(left+right) if y is not None else None
        pairs.append(row)
    if record is not None:
        i=n//2-1
        for j in range(0,steps+1,steps//512):
            record.append(dict(case=key,t_tau=t[j],ms=t[j]*tau*1e3,spring=x[j],
                  pair=2*(u[i,j]+u[i+1,j])/(u0[i]+u0[i+1]),
                  rate_i_uW=rate[i,j]*tr.U0/tau*1e6,
                  rate_next_uW=rate[i+1,j]*tr.U0/tau*1e6,
                  speed_i_mm_s=abs(avg[i]@dc[:,j])/tau*1e3,
                  half_retained=energy[i+1,0,j]/h0[i+1,0],
                  force_left=f[i,0]@c[:,j],force_right=f[i,1]@c[:,j]))
    return pairs

def run(out,mesh,chosen):
    start=time.perf_counter()
    configs={row['case'] for row in verify(out)}
    specs=sorted(configs)
    if chosen:
        assert set(chosen)<=configs|{SOURCE}
        specs=sorted(set(chosen))
    elif mesh in (48,96):
        specs=[SOURCE]+specs
    count,steps=SPECS[mesh]
    rows,paths=[],[]
    path=out/f'mesh{mesh}.csv'
    assert not path.exists()
    for ix,key in enumerate(specs,1):
        n,p,l=int(key[1:3]),int(key[4:6]),int(key[7:])
        m=solve(n,p,l/100,mesh,count)
        for width in ([.1] if key==SOURCE else [.1,.3]):
            trace=paths if mesh==96 and width==.1 and (n==8 or key==SOURCE) else None
            rows.extend(measure(key,m,width,steps,trace))
        if ix%10==0 or ix==len(specs):
            print(mesh,ix,'of',len(specs),round(time.perf_counter()-start,1),'seconds',flush=True)
    save(path,rows)
    if paths:
        save(out/'centre_paths.csv',paths)
    info=dict(mesh=mesh,modes=count,steps=steps,cases=specs,numpy=np.__version__,
              scipy=scipy.__version__,python=sys.version.split()[0],code=sha(Path(__file__)))
    (out/f'mesh{mesh}.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('mesh',type=int,nargs='+',choices=SPECS)
    p.add_argument('--cases',nargs='+')
    args=p.parse_args()
    for mesh in args.mesh:
        run(args.out,mesh,args.cases)
