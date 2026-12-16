"""T484. Save all forecasts before scoring future points or peaks."""
import sys
from pathlib import Path
import json
import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'T483_ridge_forecast'
sys.path.insert(0, str(OLD))
import predict as prev

DT = .080
N = 9
LOCAL = ('stay', 'line', 'arc', 'rotation')
MATCH = ('place', 'chord', 'sphere')
PHASE = ('centre', 'old', 'half', 'constant', *MATCH, 'signed', 'linear')
CLOCK = ('clock', 'old', 'phase_only', 'new_centre', 'sphere')
DIAG = ('leverage', 'step', 'change')


def dot(x, y):
    return (x*y).sum(axis=-1, keepdims=True)


def length(x):
    return np.linalg.norm(x, axis=-1, keepdims=True)


def unit(x):
    d = length(x)
    assert np.all(d > 1e-12)
    return x/d


def angle(x, y):
    return np.arctan2(length(np.cross(x, y)), dot(x, y))


def incoming(x, y):
    theta = angle(x, y)
    assert np.all(theta < np.pi-1e-8)
    return (dot(x, y)*y-x)/np.sinc(theta/np.pi)


def carry(v, x, y):
    den = 1+dot(x, y)
    assert np.all(den > 1e-10)
    return v - dot(v, y)*(x+y)/den


def advance(c, v):
    theta = length(v)
    return c*np.cos(theta) + v*np.sinc(theta/np.pi)


def local_forecasts(f):
    a, b, c = f['points']
    arc = advance(c, f['v'])
    h = np.cross(b-a, c-b)
    d = length(h)
    axis = h/np.where(d > 1e-12, d, 1.)
    centre = dot(c, axis)*axis
    r = c-centre
    theta = np.arctan2(dot(axis, np.cross(b-centre, r)), dot(b-centre, r))
    step = theta*f['scale']
    rotate = centre + np.cos(step)*r + np.sin(step)*np.cross(axis, r)
    pred = dict(stay=c, line=unit(c+f['dc']), arc=arc,
                rotation=np.where(d > 1e-12, rotate, arc))
    for p in pred.values():
        np.testing.assert_allclose(length(p), 1, atol=1e-10, rtol=0)
    return pred, (d[..., 0] <= 1e-12)


def features(t, a, indices):
    k = np.array(indices, dtype=int)
    x = prev.history(t, a, k)
    # In T483 each component is stored at lags 0, 80, 160 in that order.
    c, b, old = x['both'][:, 9:].reshape(-1, 2, 3, 3).transpose(3, 0, 1, 2)
    for s in (old, b, c):
        np.testing.assert_allclose(length(s), 1, atol=1e-10, rtol=0)
    h = (DT/(t[k]-t[k-80]))[:, None, None]
    g = (DT/(t[k-80]-t[k-160]))[:, None, None]
    v = incoming(b, c)*h
    w = carry(incoming(old, b)*g, b, c)
    p = x['self'][:, 0:1]
    assert p.min() > 0
    return dict(x=x, points=(old, b, c), c=c, v=v, w=w, scale=h, p=p,
                dc=(c-b)*h, db=(b-old)*g, ref=x['self'][:, [3, 6]]/p,
                linear=np.column_stack([x['self'], np.stack([c, v, w], axis=2).reshape(len(k), -1)]),
                step=length(v).mean(axis=(1, 2)), change=length(v-w).mean(axis=(1, 2)))


def neighbours(f, bank):
    a, b = f['p'][:, None], bank['p'][None]
    ref = ((f['ref'][:, None]-bank['ref'][None])**2).sum(axis=-1)
    ref += ((2*(a-b)/(a+b))**2)[..., 0]
    x, y = bank['c'][None], f['c'][:, None]
    def sq(u):
        return (u*u).sum(axis=(-2, -1))
    place = ref+sq(angle(x, y))
    sphere = place.copy()
    chord = ref+sq(x-y)
    for key in ('v', 'w'):
        sphere += sq(f[key][:, None]-carry(bank[key][None], x, y))
    for key in ('dc', 'db'):
        chord += sq(f[key][:, None]-bank[key][None])
    return {key: np.argsort(d, axis=1, kind='stable')[:, :N]
            for key, d in zip(MATCH, (place, chord, sphere))}


def leverage(f, train):
    x = train['x']['both']
    z = (x-x.mean(0))/x.std(0)
    q = (f['x']['both']-x.mean(0))/x.std(0)
    return (q*np.linalg.solve(z.T@z+5*np.eye(z.shape[1]), q.T).T).sum(axis=1)


def training():
    t, a = prev.angles('run1')
    rows = prev.train_rows(t, a, prev.target_signal('run1'), 'online')
    assert len(rows) == 98
    k, l, r = (np.array([s[key] for s in rows]) for key in ('issue', 'left', 'right'))
    assert np.all((k < l) & (l < r))
    bank = features(t, a, k)
    y = np.array([[s['phase'], s['delay']] for s in rows])
    bank.update(k=k, shift=y[:, 0]-.5, wait=t[l]-t[k], duration=t[r]-t[l],
                model=prev.fit({**bank['x'], 'linear': bank['linear']}, y))
    bank['leverage'] = leverage(bank, bank)
    return bank


def forecast(f, bank):
    base = prev.apply(bank['model'], {**f['x'], 'linear': f['linear']})
    g = base['both_phase']-.5
    sign = np.sign(g)
    idx = neighbours(f, bank)
    shift = bank['shift']
    phase = dict(centre=np.full(len(g), .5), old=.5+g, half=.5+g/2,
                 constant=.5+sign*np.median(abs(shift)), linear=base['linear_phase'])
    for name, ids in idx.items():
        phase[name] = .5 + sign*np.median(abs(shift[ids]), axis=1)
    ids = idx['sphere']
    phase['signed'] = .5+np.median(shift[ids], axis=1)
    wait = np.median(bank['wait'][ids], axis=1)
    span = np.median(bank['duration'][ids], axis=1)
    delay = dict(old=base['both_delay'], phase_only=base['phase_only_delay'],
                 new_centre=wait+.5*span, sphere=wait+phase['sphere']*span)
    return {**{m+'_phase': phase[m] for m in PHASE},
            **{m+'_delay': v for m, v in delay.items()},
            'wait':wait, 'duration':span, 'leverage':leverage(f,bank),
            'step':f['step'], 'change':f['change']}, idx


def inputs():
    return [HERE/'PLAN.md', HERE/'wave.py', HERE/'grade_wave.py',
            OLD/'predict.py', OLD/'results/freeze.json',
            *[prev.DATA/p for p in prev.FILES.values()],
            *[OLD/'results'/f'{r}_forecasts.csv' for r in prev.TEST]]


def manifest(out):
    return {p.relative_to(HERE.parent).as_posix() if p in inputs() else 'output/'+p.name:
            prev.sha(p) for p in inputs()+[out/n for n in ('reference.json', 'forecasts.csv', 'paths.npz')]}


def freeze(out):
    old_hash = json.loads((OLD/'results/freeze.json').read_text())
    for p in inputs():
        if p.name in old_hash and p.parent != HERE:
            assert prev.sha(p) == old_hash[p.name], p
    bank = training()
    reference = {key: float(np.quantile(bank[key], .90)) for key in DIAG}
    reference.update(training_n=len(bank['k']), median_absolute=float(np.median(abs(bank['shift']))))
    rows, paths = [], {}
    for run in prev.TEST:
        t, a = prev.angles(run)
        live, _ = prev.live(t, a)
        original = prev.read(OLD/'results'/f'{run}_forecasts.csv')
        k = np.array([r['issue'] for r in live])
        np.testing.assert_array_equal(k, [int(r['issue']) for r in original])
        f = features(t, a, k)
        values, idx = forecast(f, bank)
        points, fallback = local_forecasts(f)
        for field, prior in [('old_phase','both_phase'), ('old_delay','both_delay'),
                             ('phase_only_delay','phase_only_delay')]:
            np.testing.assert_allclose(values[field], [float(r[prior]) for r in original],
                                       rtol=0, atol=1e-12)
        for i, s in enumerate(live):
            rows.append(dict(run=run, seq=s['seq'], issue=k[i], issue_s=t[k[i]],
                             clock_delay=s['clock'], **{m:q[i] for m,q in values.items()},
                             **{m+'_issues':' '.join(map(str,bank['k'][ids[i]]))
                                for m,ids in idx.items()}))
        for name, val in dict(issue=k, a=f['points'][0], b=f['points'][1],
                              **points, fallback=fallback).items():
            paths[run+'_'+name] = val
        print(run, len(live), 'forecasts')
    out.mkdir(exist_ok=False)
    prev.dump(out/'reference.json', reference)
    prev.save(out/'forecasts.csv', rows)
    np.savez_compressed(out/'paths.npz', **paths)
    prev.dump(out/'freeze.json', manifest(out))
    print('Frozen', prev.sha(out/'freeze.json'))


if __name__ == '__main__':
    freeze(Path(sys.argv[1]))
