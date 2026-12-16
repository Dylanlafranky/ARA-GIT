"""Exploratory only. Vary lookback and forecast horizon separately at fixed issues."""
from pathlib import Path
import sys
import numpy as np
from wave import prev, angle, length, advance, incoming
from diagnose import point_at


def examine(out):
    forecasts = prev.read(out/'forecasts.csv')
    reference = prev.read(out/'step_summary.csv')
    by_case = []
    for run in prev.TEST:
        t,a = prev.angles(run)
        k = np.array([int(r['issue']) for r in forecasts if r['run']==run])
        c = point_at(t,a,k)
        for past in (20,40,80):
            v = incoming(point_at(t,a,k-past), c)
            for ahead in (20,40,80):
                w = -incoming(point_at(t,a,k+ahead), c)
                assert np.all(length(w)>0) and np.all(length(v)>0)
                y = point_at(t,a,k+ahead)
                g = v*(.001*ahead/(t[k]-t[k-past]))[:,None,None]
                degree = lambda u: np.degrees(u)[...,0]
                err = degree(angle(advance(c,g),y))
                turn = degree(angle(v,w))
                # Diagnostic only. Uses future endpoint distance, so unavailable as a forecast.
                true_step = v*length(w)/length(v)
                fixed = degree(angle(advance(c,true_step),y))
                for j,link in enumerate(('12','23')):
                    by_case.append((run,link,past,ahead,np.column_stack(
                        [degree(length(w))[:,j], err[:,j],turn[:,j],fixed[:,j],degree(length(g))[:,j]])))
    results=[]
    for run in (*prev.TEST,'free'):
        which = prev.TEST[:2] if run=='free' else [run]
        for link in ('12','23'):
            for past in (20,40,80):
                for ahead in (20,40,80):
                    s = np.vstack([v for r,l,p,h,v in by_case if r in which and l==link and p==past and h==ahead])
                    m = s.mean(axis=0)
                    row = dict(run=run,link=link,past_ms=past,ahead_ms=ahead,n=len(s),stay=m[0],arc=m[1],
                               turned_over_90=int((s[:,2]>90).sum()),using_true_step=m[3],
                               projected_over_180=int((s[:,4]>180).sum()))
                    results.append(row)
                    if past==ahead:
                        prior = next(r for r in reference if r['run']==run and r['link']==link and int(r['h'])==past)
                        assert abs(float(prior['arc'])-row['arc'])<1e-9
                        assert int(prior['turn_over_90'])==row['turned_over_90']
                    if run=='free':
                        print(link,past,ahead,*(round(x,3) for x in list(row.values())[5:]))
    prev.save(out/'horizons.csv',results)


if __name__=='__main__':
    examine(Path(sys.argv[1]))
