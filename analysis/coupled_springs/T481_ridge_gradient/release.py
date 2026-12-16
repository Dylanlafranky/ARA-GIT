"""Observe the new 3D releases only after verifying the initial-condition forecasts."""
from predict import locked
from model import *
from argparse import ArgumentParser
import time,json,scipy

LEVELS=(1.4,1.3,1.2,1.1,1.,.9,.8,.7,.6)

def observe_event(a,run,j):
    trade=run.trade(j)
    keys=['exchange_x','exchange_ms','rate_uW','first_x','still_behind','lost_ahead','residual']
    if trade is None:
        return {'crossings':0,**dict.fromkeys(keys)}
    (rate,y,u),first,count=trade
    # Exact residual of the geometric prediction. Report both terms separately.
    behind=2*u[:j].sum()
    lost=2*(a.u0[j:].sum()-u[j:].sum())
    x=2*u.sum()
    assert abs((x-a.front[j-1])-(behind-lost))<1.e-9
    return dict(crossings=count,exchange_x=x,exchange_ms=1000*y/a.ref,rate_uW=rate*a.total*a.ref*1.e6,
                first_x=2*first[2].sum(),still_behind=behind,lost_ahead=lost,residual=x-a.front[j-1])

def local(a,u,r):
    j=a.n//2
    left,right=r[j-1:j+1]
    active=min(left,right)>1e-7
    share=2*min(left,right)/(left+right) if active else 0.
    pair=u[j-1]+u[j]
    return dict(balance=share,active=int(active),near_uW=left*a.total*a.ref*1e6,
                far_uW=right*a.total*a.ref*1e6,near_uJ=u[j-1]*a.total*1e6,
                far_uJ=u[j]*a.total*1e6,pair_estimate=2*pair/(a.u0[j-1]+a.u0[j]),
                calibrated_estimate=2*(pair+a.u0[j+1:].sum()))

def replay(mesh):
    checks=[]
    for width,label in ((.1,'primary'),(.3,'smooth')):
        old=read(OLD/(label+'_centres.csv'))
        for k in ['N04P12M000','N08P18M005','N10P12M050','N12P18M015']:
            ref=next(r for r in old if r['case']==k)
            n=int(float(ref['turns']))
            b=helix(n,int(float(ref['pitch'])),float(ref['load'])/100,mesh)
            a=Initial(b,width)
            run=Release(a,SPECS[mesh][1])
            r=observe_event(a,run,n//2)
            checks.append(dict(source=k,s=width,x_error=abs(r['exchange_x']-float(ref['B_spring'])),
                               time_error_ms=abs(r['exchange_ms']-float(ref['B_ms']))))
    assert max(v['x_error'] for v in checks)<1.e-6
    return checks

def run_release(out,mesh,chosen):
    plan=locked(out)
    lookup={(r['case'],r['s']):r for r in plan}
    cases=list(grid())
    if chosen:
        cases=[t for t in cases if t[0] in chosen]
        assert len(cases)==len(chosen)
    start=time.perf_counter()
    joins,levels,paths,metadata=[],[],[],[]
    if mesh==96:
        write(out/'replay.csv',replay(mesh))
        print('T480 replay passed',flush=True)
    for k,(name,n,pitch,load) in enumerate(cases,1):
        b=helix(n,pitch,load,mesh)
        for w in WIDTHS:
            s=w/100
            a=Initial(b,s)
            old=lookup[name,str(s)]
            if mesh==96:
                assert abs(float(old['geometry'])-a.front[n//2-1])<1.e-7
            run=Release(a,SPECS[mesh][1])
            key=dict(case=name,turns=n,pitch_mm=pitch,mass_fraction=load,s=s)
            info=dict(**key,trough_ms=run.stop*1000/a.ref,trough_x=run.x[-1],
                      energy_error=run.error,U0_uJ=a.total*1.e6,reference_omega=a.ref,
                      tip_extension_um=-a.z0[0]*1.e6)
            metadata.append(info)
            for j in range(1,n):
                r=observe_event(a,run,j)
                joins.append(dict(**key,join=j,offset=j-n//2,front_this_mesh=a.front[j-1],**r))
            for level in LEVELS:
                t=run.passage(level)
                values=dict.fromkeys(local(a,a.u0,np.zeros(n))) if t is None else local(a,*run.at(t))
                levels.append(dict(**key,whole=level,time_ms=1000*t/a.ref if t is not None else None,**values))
            if mesh==96 and n==8 and pitch==11 and load==.10:
                for pos in range(0,len(run.y),len(run.y)//512):
                    t=run.y[pos]
                    paths.append(dict(**key,frame=pos//(len(run.y)//512),time_ms=1000*t/a.ref,
                            whole=run.x[pos],**local(a,run.u[:,pos],run.rate[:,pos])))
        if k%8==0 or k==len(cases):
            print(mesh,k,'of',len(cases),round(time.perf_counter()-start,1),'s',flush=True)
    write(out/f'joins{mesh}.csv',joins)
    write(out/f'levels{mesh}.csv',levels)
    write(out/f'runs{mesh}.csv',metadata)
    if paths:
        write(out/'example_paths.csv',paths)
    writeinfo=dict(cases=[x[0] for x in cases],modes=SPECS[mesh][0],steps=SPECS[mesh][1],
                   mesh=mesh,code=sha(Path(__file__)),python=sys.version.split()[0],
                   numpy=np.__version__,scipy=scipy.__version__)
    (out/f'method{mesh}.json').write_text(json.dumps(writeinfo,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('mesh',type=int,nargs='+',choices=SPECS)
    p.add_argument('--cases',nargs='+')
    args=p.parse_args()
    for m in args.mesh:
        run_release(args.out,m,args.cases)
