"""Follow up the two T481 overlap terms at the already selected T482 events."""
from prepare import *
def separate(out):
    locked(out)
    selected={r['case']:r for r in read(out/'releases_96.csv') if r['window_ms']=='0'}
    result=[]
    for scales,cases in CASES.values():
        b=beam(96,scales,256)
        for name,off in cases:
            tr=Trace(b,off)
            r=selected[name]
            t=float(r['time_ms'])*.001
            phase=tr.w*t
            strain=tr.V@(tr.amp*np.cos(phase))
            derivative=tr.V@(-tr.amp*tr.w*np.sin(phase))
            loss=-1e6*np.sum(strain*derivative,axis=1)
            by_turn=np.sum(strain**2,axis=1)*.5/tr.total
            left=by_turn[:4].sum()
            far=by_turn[4:].sum()
            lost=tr.q[2:].sum()-far
            half=2*sum(tr.q[2:])
            assert abs(half+2*(left-lost)-float(r['x']))<1e-6
            assert max(abs(loss[3:5]-float(r['power_uW'])))<.001
            result.append(dict(case=name,projected_half_x=half,left_pct=100*left,
                       lost_ahead_pct=100*lost,x_rebuilt=half+2*(left-lost),
                       rate4_uW=loss[3],rate5_uW=loss[4],
                       **{f'U{i+1}_uJ':v*tr.total*1e6 for i,v in enumerate(by_turn)}))
    save(out/'overlap.csv',result)
    for r in result:
        print(r['case'],r['left_pct'],r['lost_ahead_pct'],r['x_rebuilt'])
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    separate(p.parse_args().out)
