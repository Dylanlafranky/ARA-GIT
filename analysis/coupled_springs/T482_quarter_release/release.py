"""Compute the static shapes again with T479 beam modes, then release."""
from prepare import *
import time
def run(out):
    plan=locked(out)
    assert len(plan)==5
    began=time.time()
    results,events,paths=[],[],[]
    for mesh,modes,n in [(48,128,8192),(96,256,16384),(192,384,32768)]:
        ref=archive(mesh)
        for geom,(scales,cases) in CASES.items():
            b=beam(mesh,scales,modes)
            for name,d in cases:
                tr=Trace(b,d)
                assert abs(tr.static*1e6/float(ref[name]['total_uJ'])-1)<1e-5
                assert max(abs(tr.q0[i]-float(ref[name][f'q{i+1}_pct'])/100) for i in range(4))<1e-5
                tr.survey(n)
                if mesh==96:
                    for j in range(0,n+1,8):
                        x,u,v,l,r=tr.arr[:,j]
                        paths.append(dict(case=name,time_ms=tr.time[j]*1000,x=x,
                         u4_uJ=u*tr.total*1e6,u5_uJ=v*tr.total*1e6,loss4_uW=l*tr.total*1e6,loss5_uW=r*tr.total*1e6))
                for width in [0,.0001]:
                    hits=tr.events(width)
                    best=max(hits,key=lambda r:r['power_uW']) if hits else {}
                    tag=dict(mesh=mesh,case=name,window_ms=1000*width)
                    for j,h in enumerate(hits):
                        events.append(dict(**tag,index=j+1,chosen=int(h is best),**h))
                    results.append(dict(**tag,modes=modes,samples=n,max_hz=tr.w[-1]/(2*np.pi),
                        static_uJ=1e6*tr.static,retained=tr.total/tr.static,
                        moving_share=sum(tr.q[:2]),max_quarter_gap=max(abs(tr.q-tr.q0)),energy_error=tr.err,
                        trough_ms=tr.stop*1000,ridge_ms=tr.ridge*1000 if tr.ridge else None,
                        crossings=len(hits),winner=hits.index(best)+1 if hits else None,
                        first_x=hits[0]['x'] if hits else None,x=best.get('x'),
                        time_ms=best.get('time_ms'),power_uW=best.get('power_uW')))
                print(mesh,name,'done',round(time.time()-began,1),flush=True)
                del tr
            del b
        save(out/f'releases_{mesh}.csv',[r for r in results if r['mesh']==mesh])
        save(out/f'events_{mesh}.csv',[v for v in events if v['mesh']==mesh])
        if mesh==96: save(out/'paths.csv',paths)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    run(p.parse_args().out)
