"""T484. Compare saved forecasts with later positions and instrument speed peaks."""
import sys
import json
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from wave import prev, OLD, LOCAL, PHASE, CLOCK, DIAG, angle, manifest


def compare_paths(out):
    rows = []
    with np.load(out/'paths.npz') as paths:
        for run in prev.TEST:
            t, a = prev.angles(run)
            k = paths[run+'_issue']
            keep = np.flatnonzero(k+80 < len(t))
            future = k[keep]+80
            s = prev.history(t, a, future)['both'][:, 9:].reshape(-1, 2, 3, 3)[..., 0]
            np.testing.assert_allclose(np.linalg.norm(s, axis=2), 1., rtol=0, atol=1e-10)
            errors = {m:np.rad2deg(angle(paths[run+'_'+m][keep], s))[...,0] for m in LOCAL}
            for i, j in enumerate(keep):
                for link in (0, 1):
                    rows.append(dict(run=run, issue=int(k[j]), issue_s=t[k[j]], link=('12','23')[link],
                                     horizon_ms=1000*(t[future[i]]-t[k[j]]),
                                     fallback=int(paths[run+'_fallback'][j,link]),
                                     x=s[i,link,0], y=s[i,link,1], z=s[i,link,2],
                                     **{m:errors[m][i,link] for m in LOCAL}))
    return rows


def peaks(out):
    forecasts = {(r['run'],r['issue']):r for r in prev.read(out/'forecasts.csv')}
    rows = []
    for s in prev.read(OLD/'results/online_scores.csv'):
        p = forecasts.pop((s['run'], s['issue']))
        for key in ('seq','issue_s'):
            assert float(s[key]) == float(p[key])
        r = {k:(v if k=='run' or k.endswith('_issues') else float(v)) for k,v in p.items()}
        r.update({k:float(s[k]) for k in ('phase','delay','peak_s','left_s','right_s')})
        r['seq'],r['issue'] = int(r['seq']),int(r['issue'])
        r.update({name+'_error':r[name+'_phase']-r['phase'] for name in PHASE})
        rows.append(r)
    return rows, list(forecasts)


def stats(rows, reference):
    def col(k):
        return np.array([r[k] for r in rows])
    d = col('phase')-.5
    valid = abs(d)>1e-10
    delay = col('delay')
    l = col('left_s')-col('issue_s')
    r = col('right_s')-col('issue_s')
    ans = dict(n=len(rows), observed_mean_abs=float(abs(d).mean()), ties=int((~valid).sum()),
               lead_ms=float(1000*delay.mean()),phase={}, clock={}, diagnostic={})
    for name in PHASE:
        g = col(name+'_phase')-.5
        error = abs(g-d)
        ok = valid & (d*g>0)
        rho = spearmanr(abs(g),abs(d)).statistic if np.ptp(abs(g))>1e-12 else None
        ans['phase'][name] = dict(mae=float(error.mean()), median=float(np.median(error)),
            size_mae=float(abs(abs(g)-abs(d)).mean()), mean_abs=float(abs(g).mean()), rho=rho,
            correct=int(ok.sum()), overshot=int((ok & (abs(g)>abs(d)+1e-10)).sum()),
            correct_mae=float(error[ok].mean()) if np.any(ok) else None,
            other_mae=float(error[~ok].mean()) if np.any(~ok) else None)
    for name in CLOCK:
        est = col(name+'_delay')
        ans['clock'][name] = dict(mae_ms=float(1000*abs(est-delay).mean()),
            inside=int(((est>l)&(est<r)).sum()), nonpositive=int((est<=0).sum()))
    ans['clock_details'] = dict(wait_mae_ms=float(1000*abs(col('wait')-l).mean()),
        duration_mae_ms=float(1000*abs(col('duration')-(r-l)).mean()),
        inconsistent=int(((col('sphere_delay')<=col('wait')) |
                          (col('sphere_delay')>=col('wait')+col('duration'))).sum()))
    g = col('old_phase')-.5
    for key in DIAG:
        high = col(key)>reference[key]
        for label, group in [('within',~high),('high',high)]:
            ok = group & valid & (d*g>0)
            if not group.any():
                continue
            ans['diagnostic'][key+'_'+label] = dict(n=int(group.sum()),
                observed=float(abs(d[group]).mean()),forecast=float(abs(g[group]).mean()),
                mae=float(abs(d[group]-g[group]).mean()), correct=int(ok.sum()),
                overshot=int((ok & (abs(g)>abs(d)+1e-10)).sum()))
    return ans


def block(rows):
    rng = np.random.default_rng(484)
    by_run = []
    for run in prev.TEST[:2]:
        idx = np.array([j for j,r in enumerate(rows) if r['run']==run])
        n = len(idx)
        starts = rng.integers(n,size=(5000,(n+7)//8,1))
        by_run.append(idx[((starts+np.arange(8))%n).reshape(5000,-1)[:,:n]])
    draws = np.column_stack(by_run)
    result = {}
    for name in PHASE:
        if name == 'sphere':
            continue
        delta = np.array([abs(r[name+'_error'])-abs(r['sphere_error']) for r in rows])
        result[name] = dict(gain=float(delta.mean()),
                            interval=np.quantile(delta[draws].mean(axis=1),[.025,.975]).tolist())
    return result


def grade(out):
    assert manifest(out) == json.loads((out/'freeze.json').read_text())
    ref = json.loads((out/'reference.json').read_text())
    local = compare_paths(out)
    scored, tail = peaks(out)
    result = dict(reference=ref, no_full_swing=tail, paths={}, swings={})
    for run in (*prev.TEST, 'free'):
        def include(r):
            return r['run'] in prev.TEST[:2] if run=='free' else r['run']==run
        result['paths'][run] = {}
        for link in ('12','23'):
            rows = [r for r in local if include(r) and r['link']==link]
            result['paths'][run][link] = dict(n=len(rows),fallback=sum(r['fallback'] for r in rows),
                **{m:float(np.mean([r[m] for r in rows])) for m in LOCAL})
        result['swings'][run] = stats([r for r in scored if include(r)], ref)
    result['phase_gains'] = block([r for r in scored if r['run'] in prev.TEST[:2]])
    def phase(r,m):
        return result['swings'][r]['phase'][m]['mae']
    main = all(phase('free','sphere') <= .95*phase('free',m)
               and all(phase(r,'sphere') < phase(r,m) for r in prev.TEST[:2]) for m in ('old','centre'))
    extra = all(phase(r,'sphere') < phase(r,m) for r in prev.TEST[:2]
                for m in ('half','constant','place','chord'))
    def local_win(m):
        return all(s['arc']<s[m] for r in prev.TEST[:2] for s in result['paths'][r].values())
    result['criteria'] = dict(arc_beats_stay=local_win('stay'), arc_beats_line=local_win('line'),
                              primary=main, beats_controls=extra, spherical_advantage=main and extra)
    prev.save(out/'local_degrees.csv', local)
    prev.save(out/'scores.csv', scored)
    prev.dump(out/'summary.json', result)
    print('Criteria', result['criteria'])
    for run,s in result['swings'].items():
        print(run,s['n'],'phase MAE (%)', {k:round(100*v['mae'],3) for k,v in s['phase'].items()})
        print('clock (ms)', {k:round(v['mae_ms'],1) for k,v in s['clock'].items()})
        print('path (degrees)', {k:{m:round(v[m],2) for m in LOCAL} for k,v in result['paths'][run].items()})


if __name__ == '__main__':
    grade(Path(sys.argv[1]))
