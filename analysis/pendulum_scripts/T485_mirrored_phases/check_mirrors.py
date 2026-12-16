"""Post-score diagnostics. Are other arms close to their own known turn at issue?"""
from score_halves import *


def explore(out):
    paths=prev.read(out/'local.csv')
    peaks=prev.read(out/'cycles.csv')
    info=prev.read(out/'forecasts.csv')
    source={(r['run'],int(r['arm']),int(r['issue'])):int(r['turn']) for r in info}
    detail=[]
    for run in RUNS:
        t,a=prev.angles(run)
        turns=[np.asarray(prev.turns(a[:,j])) for j in range(3)]
        for r in paths:
            if r['run']!=run or not int(r['mirror_ok']):
                continue
            i,k=int(r['arm']),int(r['issue'])
            c=source[run,i,k]
            for arm in ARMS:
                j=arm-1
                ex=turns[j]
                pos=np.searchsorted(ex[:,1],k,side='right')-1
                u=int(ex[pos,0]) if pos>=0 else -1
                if arm==i:
                    assert u==c
                delta=int(u-c) if u>=0 else None
                kind=('source' if arm==i else 'unknown' if u<0 else
                      '0-20' if abs(delta)<=20 else '21-80' if abs(delta)<=80 else 'over80')
                future=a[k+80,j]
                linear=a[k,j]+.08*(a[k,j]-a[k-20,j])/(t[k]-t[k-20])
                mirror=a[2*c-k-80,j]
                err=np.degrees(abs(mirror-future))
                assert abs(err-float(r['mirror_deg_'+str(arm)]))<1e-10
                detail.append(dict(run=run,trigger=i,issue=k,turn=c,arm=arm,last_known_turn=u,
                    gap_samples=delta if delta is not None else '',group=kind,
                    confirmed_low=int(a[ex[pos,1],j]>a[u,j]) if pos>=0 else '',
                    hold=np.degrees(abs(a[k,j]-future)),mirror=err,linear=np.degrees(abs(linear-future))))
    summary=[]
    def selected(r,run):
        return r['run'] in FREE if run=='free' else r['run']==run
    for run in (*RUNS,'free'):
        for key in ('source','all_others','0-20','21-80','over80','unknown'):
            z=[r for r in detail if selected(r,run) and
               (r['group']!='source' if key=='all_others' else r['group']==key)]
            if not z:
                continue
            summary.append(dict(run=run,group=key,n=len(z),**{k:mean(z,k) for k in ('hold','linear','mirror')},
                                mirror_beats_hold=sum(int(r['mirror']<r['hold']) for r in z)))
    prev.save(out/'alignment_cases.csv',detail)
    prev.save(out/'alignment.csv',summary)
    rng=np.random.default_rng(2485)
    tests=[]
    for arm in ARMS:
        for model in ('circle','previous','ramp'):
            def gains(run):
                x=[r for r in peaks if int(r['arm'])==arm and selected(r,run)]
                return 100*(columns(x,model+'_shape')-columns(x,'mirror_shape'))
            for run in (*RUNS,'free'):
                diff=gains(run)
                sums=sum(blocks(gains(s),rng) for s in FREE) if run=='free' else blocks(diff,rng)
                lo,hi=np.quantile(sums/len(diff),[.025,.975])
                tests.append(dict(arm=arm,run=run,reference=model,n=len(diff),mirror_wins=int((diff>1e-10).sum()),
                                  gain_pp=diff.mean(),median_gain_pp=np.median(diff),low_pp=lo,high_pp=hi))
    prev.save(out/'shape_checks.csv',tests)
    for z in summary:
        if z['run'] in ('free','run2','run3'):
            print(z['run'],z['group'],z['n'],*(round(z[k],3) for k in ('hold','linear','mirror')))
    for z in tests:
        if z['arm']==2 and z['run']=='free':
            print(z)


if __name__=='__main__':
    explore(Path(sys.argv[1]))
