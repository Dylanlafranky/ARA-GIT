"""Post-score explanations. No refitting or replacement of the 80 ms forecast."""
from pathlib import Path
import sys
import numpy as np
from wave import prev, angle, dot, length, advance, unit, incoming


def point_at(t, a, k):
    # Use complex coordinates to compute the pair directly at arbitrary lags.
    z = (a[k] + 1j*(a[k]-a[k-20])/((t[k]-t[k-20])[:, None]*(2*np.pi/1.333)))/np.pi
    return pair(z)


def pair(z):
    p = abs(z)**2
    ij = np.conj(z[:, :-1])*z[:, 1:]
    return np.stack([np.diff(p,axis=1), 2*ij.real, 2*ij.imag],axis=2)/(p[:, 1:]+p[:, :-1])[...,None]


def explore(out):
    rows = prev.read(out/'forecasts.csv')
    signed = prev.read(out/'scores.csv')
    loc = prev.read(out/'local_degrees.csv')
    walk = []
    for run in prev.TEST:
        t, a = prev.angles(run)
        k = np.array([int(r['issue']) for r in rows if r['run']==run])
        assert (k+80<len(t)).all()
        c = point_at(t,a,k)
        for h in [20, 40, 80]:
            b = point_at(t,a,k-h)
            y = point_at(t,a,k+h)
            # Fixed nominal horizon and recorded duration of the preceding segment.
            ratio = (h/1000/(t[k]-t[k-h]))[:,None,None]
            v = incoming(b,c)
            w = -incoming(y,c)
            arc = advance(c,v*ratio)
            line = unit(c+ratio*(c-b))
            turn = np.degrees(angle(v,w))[...,0]
            left = np.degrees(length(v))[...,0]
            right = np.degrees(length(w))[...,0]
            arc_err = np.degrees(angle(arc,y))[...,0]
            line_err = np.degrees(angle(line,y))[...,0]
            for i, j in enumerate(k):
                for col, link in enumerate(('12','23')):
                    defined = min(left[i,col],right[i,col])>1e-9
                    walk.append(dict(run=run,issue=int(j),link=link,h=h,before=left[i,col],after=right[i,col],
                                     turn=turn[i,col] if defined else '', arc=arc_err[i,col],
                                     line=line_err[i,col]))
    for t484,post in zip(loc,[r for r in walk if r['h']==80],strict=True):
        assert (t484['run'],int(t484['issue']),t484['link'])==(post['run'],post['issue'],post['link'])
        for a,b in [('arc','arc'),('stay','after'),('line','line')]:
            assert abs(float(t484[a])-post[b])<1e-8
    groups = []
    loss = []
    for run in (*prev.TEST,'free'):
        def include(r):
            return r['run'] in prev.TEST[:2] if run=='free' else r['run']==run
        for link in ('12','23'):
            for h in [20,40,80]:
                block = [r for r in walk if include(r) and r['link']==link and r['h']==h]
                def col(k):
                    return np.array([r[k] for r in block if r[k]!=''])
                groups.append(dict(run=run,link=link,h=h,n=len(block),defined=len(col('turn')),
                    before=col('before').mean(),stay=col('after').mean(),line=col('line').mean(),
                    arc=col('arc').mean(),turn_over_90=int((col('turn')>90).sum()),
                    under_half_step=int((col('after')<col('before')*.5).sum()),
                    arc_worse=int((col('arc')>col('after')).sum())))
        swings = [r for r in signed if include(r)]
        def shifts(k):
            return np.array([float(r[k])-.5 for r in swings])
        d = shifts('phase')
        for name in ('old','half','sphere','place','chord','signed','linear','centre','constant'):
            g = shifts(name+'_phase')
            size = abs(abs(g)-abs(d))
            cross = 2*np.minimum(abs(g),abs(d))*(g*d<0)
            np.testing.assert_allclose(size+cross,abs(g-d),atol=1e-12)
            loss.append(dict(run=run,model=name,n=len(g),size_error=size.mean(),
                             wrong_side_extra=cross.mean(),position_error=abs(g-d).mean()))
    prev.save(out/'turns_by_step.csv',walk)
    prev.save(out/'step_summary.csv',groups)
    prev.save(out/'error_parts.csv',loss)
    for r in groups:
        print(*(round(v,2) if isinstance(v,float) else v for v in r.values()))


if __name__ == '__main__':
    explore(Path(sys.argv[1]))
