"""Read-only look back at T479B. Python 3.10+. No new prediction or score.
Default uses the original power samples. --replay also uses T479's NumPy
and SciPy environment. --frames emits the eight-turn illustration as JSON.
"""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

BASE = Path(__file__).resolve().parents[1] / 'analysis/coupled_springs/T479_coil_grandchild'
RES = BASE / 'results'
CASE = 'N08P15M005'


def check_files():
    for line in (RES / 'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        digest, name = line.split(maxsplit=1)
        if name.endswith('.py') or name in ('results/power96.csv', 'results/power_paths.csv'):
            assert hashlib.sha256((BASE / name).read_bytes()).hexdigest() == digest, name


def read_csv(file):
    with (RES / file).open(newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def integrate(t, p):
    """Linear interpolation. Split an interval at a sign change. ms * µW -> nJ."""
    pos = neg = 0.
    for t0, t1, a, b in zip(t, t[1:], p, p[1:]):
        h = (t1 - t0) / 2
        assert h > 0
        if a*b < 0:
            pos += h * max(a, b)**2 / abs(a - b)
            neg += h * min(a, b)**2 / abs(a - b)
        else:
            pos += h * max(a+b, 0)
            neg -= h * min(a+b, 0)
    return pos, neg


def archived():
    by_case = defaultdict(list)
    for row in read_csv('power_paths.csv'):
        by_case[row['case']].append(row)
    meta = {r['case']: r for r in read_csv('power96.csv')}
    assert len(meta) == len(by_case) == 18
    results = {}
    for k, r in meta.items():
        rows = by_case[k]
        t = [float(s['t_ms']) for s in rows]
        p = [float(s['power_W'])*1e6 for s in rows]
        q = [float(s['regional_balance_W'])*1e6 for s in rows]
        assert len(t) == 257 and t[0] == 0 and abs(t[-1]-float(r['trough_ms'])) < 1e-9
        assert max(abs(a-b) for a,b in zip(p,q)) < 0.001
        fwd, back = integrate(t, p)
        f, b = integrate(t, q)
        assert max(abs(fwd-f),abs(back-b)) < 0.001
        results[k] = (fwd, back, 100*back/(fwd+back), float(r['peak_W'])*1e6)
    return meta, by_case, results


def replay(row, archive, mesh, frames=False):
    """Evaluate the existing solution at more wire sections, unchanged controls."""
    sys.path.insert(0, str(BASE))
    from power import flux_basis
    from simulate import SPECS
    from mechanics import solve, Trace, TIP
    import numpy as np

    modes, steps = SPECS[mesh]
    m = solve(int(row['turns']), float(row['pitch_mm']), float(row['mass_ratio']), mesh, modes)
    tr = Trace(m, .10, steps)
    peak = float(row['peak_ms'])
    end = float(row['trough_ms'])
    # Same physical times on both meshes, including T479B's previously reported peak.
    times = np.sort(np.r_[np.linspace(0, end, 4097), peak])
    star = int(np.searchsorted(times, peak))
    angle = tr.r[:, None] * tr.ref * (times/1000)
    co, dc = np.cos(angle), -tr.r[:, None]*np.sin(angle)
    show = np.sort(np.r_[np.arange(0, 4097, 16) + (np.arange(0, 4097, 16) >= star), star])
    sections = range(1,64) if frames else range(4,64,4)
    data, balances = {}, {}
    worst = 0.
    for i in sections:
        F, D, err = flux_basis(tr, i*mesh//8, .05)
        assert err < 1e-6
        p, q = [np.sum(dc*(A@co), axis=0) * tr.ref * tr.U0 * 1e6 for A in (F, D)]
        worst = max(worst, float(np.max(abs(p-q))))
        data[i/8] = p
        balances[i/8] = q
    assert worst < 0.001
    assert max(abs(data[s][star]-balances[s][star]) for s in data) < 0.001
    sampled = np.delete(data[4.5], star)[::16]
    old = np.array([float(s['power_W'])*1e6 for s in archive])
    if mesh == 96:
        assert np.max(abs(sampled-old)) < .001
        assert abs(data[4.5][star]-float(row['peak_W'])*1e6) < .001
    if frames:
        return dict(ms=times[show].round(6).tolist(), peak=int(np.searchsorted(show,star)),
                    cuts=list(data), uW=np.stack([p[show] for p in data.values()]).round(4).tolist())
    # T479 strain rows 0, 1 and 2..5 give the contributions of axial strain,
    # twist about the wire and bending. This measures storage, not flow.
    amp = m.tip[tr.k]*np.exp(-.5*(.10*tr.r)**2) / m.freq[tr.k]**2
    amp *= -TIP/(m.tip[tr.k] @ amp)
    print('Mesh',mesh,'elements/turn. Peak time (ms)',peak)
    for idx in (0,star):
        strain = m.strain[:,:,tr.k] @ (amp*co[:,idx])
        u = (strain**2).sum(axis=0)/2
        assert abs(u.sum()/tr.U0 - tr.wave(times[idx]*tr.ref/1000)) < 1.e-6
        print('t_ms, % of current storage in wire twist:',times[idx],100*u[1]/u.sum())
    print('Max absolute discrepancy vs energy derivative (µW):',worst)
    print('Dense integral towards moving end / clamp at 4.5 (nJ):', *integrate(times,data[4.5]))
    print('Turn, signed power (µW), moving-end side regional balance (µW)')
    for s,p in data.items():
        print(s, round(p[star],6), round(balances[s][star],6))
    print('Two turns → turns → half-turns. Positive = total energy gain (µW).')
    for n in (1,2,4):
        sections = np.linspace(2.5,4.5,n+1)
        gain = np.diff([data[s][star] for s in sections])
        check = np.diff([balances[s][star] for s in sections])
        assert np.allclose(gain,check,atol=.001,rtol=0)
        print(n, gain.round(6), 'total',round(gain.sum(),6))
    return np.array([p[star] for p in data.values()])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    option = ap.add_mutually_exclusive_group()
    option.add_argument('--replay',action='store_true')
    option.add_argument('--frames',action='store_true')
    args = ap.parse_args()
    check_files()
    table, traces, values = archived()
    if args.frames:
        print(json.dumps(replay(table[CASE],traces[CASE],96,True),separators=(',',':')))
        return
    print('Case, moving end nJ, clamp nJ, clamp % gross, signed peak µW')
    for k, vals in values.items():
        print(k, *[round(v,6) for v in vals])
    print('Moving end higher gross total:',sum(a>b for a,b,_,_ in values.values()))
    print('Peak towards moving end:',sum(p>0 for a,b,c,p in values.values()))
    print('Clamp share falls with mass:',sum(values[f'N{n:02}P15M000'][2] >
          values[f'N{n:02}P15M005'][2] > values[f'N{n:02}P15M050'][2]
          for n in (4,7,8,9,10,12)))
    radius, pitch = 20., 15.
    print('Length per ideal turn (mm), latitude (degrees):',
          math.hypot(2*math.pi*radius,pitch), math.degrees(math.atan2(pitch,2*math.pi*radius)))
    if args.replay:
        p,q = [replay(table[CASE],traces[CASE],mesh) for mesh in (48,96)]
        print('Largest mesh difference at the 15 sections (µW):',max(abs(p-q)))


if __name__ == '__main__':
    main()
