"""T485. Issue predictions from present/past angles, including incomplete tails."""
from pathlib import Path
import sys, json
import numpy as np
HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'T484_spherical_wave'
sys.path.insert(0, str(OLD))
from wave import prev, advance, incoming, angle, DT
from diagnose import pair, point_at

RUNS = tuple(prev.FILES)
FREE = ('run2','run3')
LINKS = ('12','23')
ARMS = (1,2,3)
BASE = ('mirror','previous','typical')
SHAPES = ('mirror','ramp','circle','previous')


def typical():
    t,a = prev.angles('run1')
    answer = {}
    for j in range(3):
        y = a[:,j]
        ex = prev.turns(y)
        up = [(t[h]-t[l],y[h]-y[l]) for (l,_),(h,_) in zip(ex,ex[1:]) if y[h]>y[l]]
        dur, height = np.median(up,axis=0)
        answer[str(j+1)] = dict(seconds=float(dur),height=float(height),n=len(up))
    return answer


def sphere_forecasts(t, a, k):
    now = point_at(t,a,k)
    values = dict(stay=now)
    for h in (20,80):
        past = point_at(t,a,k-h)
        v = incoming(past,now)*(DT/(t[k]-t[k-h]))[:,None,None]
        values['arc'+str(h)] = advance(now,v)
    return values


def reflection(a, k, c):
    # Reflection reverses time. Forward motion is later minus earlier on the right.
    j = 2*c-k-80
    assert np.all(j>=0) and np.all(j+20<=k)
    p = a[j]
    z = (p+1j*(p-a[j+20])/(.020*(2*np.pi/1.333)))/np.pi
    return p, pair(z)


def predict_peak(t, y, p, l, c, normal):
    assert p<l<c and y[l]>y[c] and y[l]>y[p]
    return dict(mirror_s=t[c]+(t[c]-t[l]), previous_s=t[c]+(t[l]-t[p]),
                typical_s=t[c]+normal['seconds'], mirror_angle=y[l],
                previous_angle=y[c]+(y[l]-y[p]),typical_angle=y[c]+normal['height'])


def origins(run,arm,t,a,normal):
    j = arm-1
    y = a[:,j]
    live,ex = prev.live(t,a[:,[j]])
    k = np.array([v['issue'] for v in live],dtype=int)
    c = np.array([v['extreme'] for v in live],dtype=int)
    low = y[k]>y[c]
    hist = (2*c-k-80>=0)
    eligible = low & (np.array([v['seq'] for v in live])>=2)
    use = eligible & hist
    geom = sphere_forecasts(t,a,k)
    u, ref = reflection(a,k[use],c[use])
    geom['mirror'] = np.full_like(geom['stay'],np.nan)
    geom['mirror'][use] = ref
    q = np.full((len(k),3),np.nan)
    q[use] = u
    geom['angle_mirror'],geom['angle_now'],geom['issue'] = q,a[k],k
    rows = []
    for i,o in enumerate(live):
        n = o['seq']
        L = ex[n-1][0]
        P = ex[n-2][0] if n>=2 else -1
        v = predict_peak(t,y,P,L,c[i],normal) if eligible[i] else {}
        row = dict(run=run,arm=arm,seq=n,issue=k[i],issue_s=t[k[i]],turn=c[i],turn_s=t[c[i]],
                   low=int(low[i]),eligible=int(eligible[i]),mirror_available=int(use[i]),
                   inside_left=int(use[i] and 2*c[i]-k[i]-80>=L),prior=P,left=L)
        for s in BASE:
            for field in ('s','angle'):
                name = s+'_'+field
                row[name] = v.get(name,'')
        rows.append(row)
    return rows,geom


def sources():
    return [HERE/n for n in ('TRIGGER_PLAN.md','PHASE_PLAN.md','predict_halves.py','score_halves.py')] + [
        OLD/'wave.py', OLD/'diagnose.py', OLD/'results/horizons.csv',
        OLD.parent/'T483_ridge_forecast/predict.py', *[prev.DATA/f for f in prev.FILES.values()]]


def manifest(out):
    files = {p.relative_to(HERE.parent).as_posix():prev.sha(p) for p in sources()}
    files.update({'out/'+n:prev.sha(out/n) for n in ('typical.json','forecasts.csv','positions.npz')})
    return files


def issue(out):
    source_hash = json.loads((OLD.parent/'T483_ridge_forecast/results/freeze.json').read_text())
    for p in sources():
        if p.name in source_hash:
            assert prev.sha(p)==source_hash[p.name]
    normal = typical()
    allrows, arrays = [],{}
    for run in RUNS:
        t,a = prev.angles(run)
        for arm in ARMS:
            rows,geo = origins(run,arm,t,a,normal[str(arm)])
            allrows.extend(rows)
            for key,val in geo.items():
                arrays[f'{run}_{arm}_{key}']=val
            print(run,arm,len(rows),'turns',sum(r['eligible'] for r in rows),'low forecasts')
    out.mkdir(exist_ok=False)
    prev.dump(out/'typical.json',normal)
    prev.save(out/'forecasts.csv',allrows)
    np.savez_compressed(out/'positions.npz',**arrays)
    prev.dump(out/'freeze.json',manifest(out))
    print('Forecast digest',prev.sha(out/'freeze.json'))


if __name__=='__main__':
    issue(Path(sys.argv[1]))
