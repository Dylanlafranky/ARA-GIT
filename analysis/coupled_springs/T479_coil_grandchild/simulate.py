"""Run the frozen cases, saving local events separately from aggregate scores."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
from argparse import ArgumentParser
import json, sys, csv, time
import scipy
import numpy as np
from mechanics import solve, Trace
from observe import trough, inspect, clocks
from predict import verify, ROOT, digest

SPECS={24:(64,2048),48:(96,4096),96:(128,8192),192:(160,16384)}

class Table:
    def __init__(self,path):
        self.fp=path.open('x',encoding='utf8',newline='')
        self.w=None
    def add(self,row):
        if not self.w:
            self.w=csv.DictWriter(self.fp,fieldnames=list(row))
            self.w.writeheader()
        self.w.writerow(row)
    def close(self):
        self.fp.close()

def control(m,steps,base,stop):
    single=Trace(m,.10,steps,single=True)
    # The first quarter period of the selected mode need not share the reference clock.
    w=single.r[0]
    target=np.arccos(.1)/w
    e=single.at(target)[0]
    syncerr=np.max(abs(2*e/single.e[:,0]-.02))
    mirror=Trace(m,.10,steps,sign=-1)
    err=max(np.max(abs(mirror.e-base.e)),np.max(abs(mirror.axial+base.axial)),
            np.max(abs(mirror.de-base.de)),abs(trough(mirror)-stop))
    return dict(sync_error=syncerr,mirror_error=err)

def sample(tr,stop,meta,f,save):
    # 257 physical snapshots per release, including the exact trough.
    archive=[]
    for i,y in enumerate(np.linspace(0,stop,257)):
        e,d,z=tr.at(y)
        data=dict(**meta,frame=i,t_ms=y*1000/tr.ref,spring=2*e.sum())
        halves=e.reshape(-1,2).sum(axis=1)
        rates=-d.reshape(-1,2).sum(axis=1)*tr.ref*tr.U0
        span=z[2::2]-z[:-2:2]
        for j in range(24):
            for arr,label in [(halves*tr.U0,'U_J'),(rates,'release_W'),(span,'span_m')]:
                data[f'h{j+1}_{label}']=arr[j] if j<len(arr) else None
        f.add(data)
        if save is not None:
            archive.append(tr.positions(y)[::tr.m.mesh//12])
    if save is not None:
        np.savez_compressed(save,xyz_m=tr.m.xyz[::tr.m.mesh//12],
                            delta_m=np.array(archive),time_ms=np.linspace(0,stop,257)*1000/tr.ref)

def run(out,mesh,selected=None):
    grid=verify(out)
    if selected:
        grid=[p for p in grid if p['case'] in selected]
        assert set(selected)=={p['case'] for p in grid}
    nmode,steps=SPECS[mesh]
    sub=out/f'mesh{mesh}'
    sub.mkdir(exist_ok=False)
    start=time.perf_counter()
    inputs=[ROOT/name for name in ['mechanics.py','observe.py','simulate.py']]
    run_info={'mesh':mesh,'steps':steps,'modes':nmode,'python':sys.version.split()[0],
              'numpy':np.__version__,'scipy':scipy.__version__,'cases':[r['case'] for r in grid],
              'code_sha256':{p.name:digest(p) for p in inputs}}
    (sub/'run.json').write_text(json.dumps(run_info,indent=2)+'\n',encoding='utf8')
    cond,detail=Table(sub/'cases.csv'),Table(sub/'halves.csv')
    history=Table(sub/'release.csv') if mesh==48 else None
    for ix,p in enumerate(grid,1):
        n=int(p['turns'])
        m=solve(n,float(p['pitch_mm']),float(p['mass_ratio']),mesh,nmode)
        a=4*(n//2)
        for width in (.10,.30):
            tr=Trace(m,width,steps)
            end=trough(tr)
            if width==.10:
                checks=control(m,steps,tr,end)
            else:
                checks={'sync_error':None,'mirror_error':None}
            info=dict(case=p['case'],width=width)
            rows=list(inspect(tr,end))
            # The nominated half was frozen before the modes were solved.
            for row in rows:
                detail.add(dict(**info,**row,selected=int(row['half'])==int(p['half'])))
            diag=clocks(tr,end,a,float(p['quarter']))
            cond.add(dict(**info,**diag,**checks,energy_error=tr.err,
                          U0_J=tr.U0,wire_kg=m.mwire,C_m_N=m.compliance,
                          wref=m.ref,least_omega=m.freq[0],retained=len(tr.r),
                          last_filter=tr.filter_at_last,
                          compliance_fraction=float(sum((m.tip/m.freq)**2)/m.compliance)))
            if history and width==.1:
                save=sub/(p['case']+'.npz') if n in (4,8) and p['pitch_mm']=='10' else None
                sample(tr,end,info,history,save)
        if ix%6==0 or ix==len(grid):
            print(mesh,ix,'of',len(grid),'elapsed',round(time.perf_counter()-start,1),'seconds',flush=True)
    cond.close()
    detail.close()
    if history:
        history.close()

if __name__=='__main__':
    ap=ArgumentParser()
    ap.add_argument('output',type=Path)
    ap.add_argument('mesh',nargs='+',type=int,choices=SPECS)
    ap.add_argument('--cases',nargs='+')
    args=ap.parse_args()
    for mesh in args.mesh:
        run(args.output,mesh,args.cases)
