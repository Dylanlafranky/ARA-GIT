"""Reproduce G1 from the saved JPL Horizons and Sèvres data. Python 3.10+, stdlib only."""
import csv
import gzip
import hashlib
import io
import json
import math
import statistics as stats
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
OUT = HERE / 'results'
G = 6.67430e-11
LIGHT = 299792458.0
DT = 10
METHODS = ('sphere', 'circle', 'straight', 'constant')
EPOCH = datetime(2014, 6, 1)


def save(name, rows):
    assert rows
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def share(a, b):
    if a < 0 or b < 0 or a+b == 0:
        raise ValueError('Share needs comparable nonnegative measurements and a nonzero total')
    return 2*a/(a+b)


def percent(estimate, actual):
    return 100*abs(estimate/actual - 1)


def forward(g0, drop, d, h):
    """All arguments in SI. Only the difference in heights enters, never the central range."""
    if not (0 < drop < g0 and 0 < d < h):
        raise ValueError('Need two decreasing positive pulls and an exterior target')
    # Keep the displacement y = 1 - x directly. Tiny Earth differences lose digits otherwise.
    y = drop/(2*g0-drop)
    log_ratio = 2*math.atanh(y)   # log((2-x)/x) = log(g0/g1)
    s2 = d/math.expm1(log_ratio/2)
    s1 = d/math.expm1(log_ratio)
    strength = g0/s2
    # Check against the conventional inverse-square calculation on the raw pair.
    assert math.isclose(s2, d/(math.sqrt(g0/(g0-drop))-1), rel_tol=5e-9)
    def decline(power, s):
        return -g0*math.expm1(-power*math.log1p(h/s))
    drops = dict(sphere=decline(2, s2), circle=decline(1, s1),
                 straight=drop*h/d, constant=0.0)
    assert math.isclose(g0-drops['sphere'], g0*(s2/(s2+h))**2, rel_tol=1e-13)
    out = dict(x_high=1-y, S_km=s2/1000, C_s2=strength, k_local_s2=2*strength,
               C_circle_s2=g0/s1, S_circle_km=s1/1000, mu_km3_s2=g0*s2**2/1e9,
               enclosed_mean_kg_m3=3*strength/(4*math.pi*G),
               july_connection=4*g0*s2/LIGHT**2)
    return out, drops


def control():
    rows = []
    for label, R in [('A', 6.4e6), ('B', 12.8e6)]:
        g, d, h = 9.8, 5e5, 2e6
        mu = g*R**2
        g1 = mu/(R+d)**2
        inv, drops = forward(g, g-g1, d, h)
        check = mu/(R+h)**2
        assert abs(inv['S_km']*1000/R-1) < 1e-10
        assert abs((g-drops['sphere'])/check-1) < 1e-10
        k = 2*mu/R**3
        trial_h = g/k
        assert math.isclose(mu/(R+trial_h)**2, 4*g/9, rel_tol=1e-12)
        rows.append(dict(body=label, g0=g, g1=g1, **inv, g2=check,
                         **{m+'_prediction':g-drops[m] for m in METHODS},
                         original_h_km=trial_h/1000, original_sphere=4*g/9, original_circle=g/2))
    for key, ratio in [('S_km',2), ('mu_km3_s2',4), ('C_s2',0.5), ('enclosed_mean_kg_m3',0.5)]:
        assert abs(rows[1][key]/rows[0][key]/ratio-1)<1e-10
    save('control.csv',rows)
    return rows


def surfaces():
    rows = []
    with (DATA / 'planets.csv').open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            mu = float(r['mu_km3_s2'])*1e9
            R = float(r['mean_radius_km'])*1000
            g = mu/R**2
            rows.append(dict(body=r['body'], S_km=R/1000, mu_km3_s2=mu/1e9, g0=g, C_s2=g/R,
                             k_local_s2=2*g/R, mean_kg_m3=3*mu/(4*math.pi*G*R**3),
                             july_connection=4*g*R/LIGHT**2))
    save('surface_reference.csv',rows)
    return {r['body']:r for r in rows}


def states(body, july=False):
    folder = DATA / 'july' if july else DATA
    jd0 = 2456839.5 if july else 2456809.5
    return read_track(folder,body,jd0)


def read_track(folder,body,jd0):
    meta = json.loads((folder / (body+'.json')).read_text(encoding='utf-8'))
    tab = gzip.decompress((folder / (body+'.csv.gz')).read_bytes())
    assert hashlib.sha256(tab).hexdigest()==meta['sha256']
    table = csv.reader(io.StringIO(tab.decode('ascii')))
    assert next(table)==['jd_tdb','x_km','y_km','z_km','vx_km_s','vy_km_s','vz_km_s']
    radii, velocities = [], []
    for i, row in enumerate(table):
        jd, x, y, z, vx, vy, vz = map(float,row)
        assert abs(jd-jd0-i/8640)<2e-9
        radii.append(math.hypot(x,y,z)*1000)
        velocities.append((vx*1000,vy*1000,vz*1000))
    assert len(radii)==meta['epochs']==17281
    return radii, velocities


def pull(v, i, stencil):
    if stencil==5:
        a = [(v[i-2][j]-8*v[i-1][j]+8*v[i+1][j]-v[i+2][j])/(12*DT)
             for j in range(3)]
    else:
        assert stencil==3
        a = [(v[i+1][j]-v[i-1][j])/(2*DT) for j in range(3)]
    return math.hypot(*a)


def stamp(i):
    return (EPOCH+timedelta(seconds=i*DT)).isoformat()


def legs(body, stencil, source, reference):
    r, v = source
    end = len(r)-3
    rows, excluded = [], []
    for peri in range(2,end):
        if not r[peri-1]>r[peri]<=r[peri+1]:
            continue
        last = peri
        while last<end and r[last+1]>r[last]:
            last += 1
        def skip(reason):
            excluded.append(dict(body=body, stencil=stencil, pericentre=stamp(peri),reason=reason))
        first = next((j for j in range(peri,last)
                      if pull(v,j,stencil)>=2.5>=pull(v,j+1,stencil)),None)
        if first is None:
            skip('no 2.5 crossing')
            continue
        i = min([first,first+1], key=lambda a:abs(pull(v,a,stencil)-2.5))
        if r[last]-r[i]<2e6:
            skip('missing outer reading')
            continue
        j, w = (min(range(i+1,last+1),key=lambda a:abs(r[a]-r[i]-dh)) for dh in [5e5,2e6])
        assert i+2<j-2 and j+2<w-2
        d, h = r[j]-r[i], r[w]-r[i]
        g0, g1 = pull(v,i,stencil),pull(v,j,stencil)
        inv, drops = forward(g0,g0-g1,d,h)
        estimates = {m:g0-drops[m] for m in METHODS}
        # Now open the third pull and the central reference range for scoring.
        observed = pull(v,w,stencil)
        reference_km = r[i]/1000
        rows.append(dict(body=body, stencil=stencil, peri_tdb=stamp(peri),
                         first_tdb=stamp(i), middle_tdb=stamp(j), last_tdb=stamp(w),
                         g0=g0,g1=g1,d_km=d/1000,h_km=h/1000,**inv,
                         range_km=reference_km, range_error_pct=percent(inv['S_km'],reference_km),
                         mu_error_pct=percent(inv['mu_km3_s2'],reference['mu_km3_s2']),
                         **{m+'_prediction':estimates[m] for m in METHODS}, g2=observed,
                         **{m+'_error_pct':percent(estimates[m],observed) for m in METHODS}))
    return rows, excluded


def summarize(rows):
    keys = ['g0','g1','d_km','h_km','g2','S_km','S_circle_km','range_km','range_error_pct',
            'C_s2','mu_km3_s2','mu_error_pct','enclosed_mean_kg_m3','july_connection','x_high']
    keys += [m+'_prediction' for m in METHODS]+[m+'_error_pct' for m in METHODS]
    med = {key:stats.median(z[key] for z in rows) for key in keys}
    accepted = (med['range_error_pct']<2 and med['sphere_error_pct']<2
                and all(med['sphere_error_pct']<med[m+'_error_pct'] for m in METHODS[1:]))
    return dict(n=len(rows), median=med,
                worst={k:max(z[k] for z in rows) for k in ['range_error_pct','sphere_error_pct','mu_error_pct']},
                per_leg_over_or_at_2pct=sum(max(z['range_error_pct'],z['sphere_error_pct'])>=2 for z in rows),
                passed=accepted)

def earth(true_km):
    rows=[]
    with (DATA/'sevres.csv').open(encoding="utf-8") as f:
        for z in csv.DictReader(f):
            g0, drop, answer = [float(z[name]) for name in ['g0_uGal','drop_085_uGal','drop_125_uGal']]
            d, h = 0.85, 1.25
            assert abs(drop/d-float(z['gradient_085_uGal_m']))<0.016
            assert abs(answer/h-float(z['gradient_125_uGal_m']))<0.016
            inv, declines = forward(g0*1e-8, drop*1e-8, d, h)
            pred = {m:1e8*declines[m] for m in METHODS}
            # Conservative first-order bound for a fall from a common reference.
            # The absolute sensitivity to drop is <= h/d, to g0 is <= (h/d)*drop/g0.
            bound = 2*(float(z['u125_uGal'])+h/d*(float(z['u085_uGal'])+drop/g0*float(z['u0_uGal'])))
            sep = abs(pred['circle']-pred['sphere'])
            err = pred['sphere']-answer
            rows.append(dict(point=z['point'],station=z['station'],g0_uGal=g0,drop085_uGal=drop,
                             **inv,**{m+'_drop_uGal':v for m,v in pred.items()},
                             drop125_uGal=answer, sphere_minus_actual_uGal=err,
                             allowance_uGal=bound,flag=abs(err)>bound,separation_uGal=sep,
                             distinguishable=sep>bound,radius_error_pct=percent(inv['S_km'],true_km)))
    assert len(rows)==8
    save('earth.csv',rows)
    return dict(n=len(rows), flagged=[z['point'] for z in rows if z['flag']],
                resolved=sum(z['distinguishable'] for z in rows),
                min_allowance_uGal=min(z['allowance_uGal'] for z in rows),
                max_gap_uGal=max(z['separation_uGal'] for z in rows),
                median_abs_error_uGal=stats.median(abs(z['sphere_minus_actual_uGal']) for z in rows),
                radius_range_km=[fn(z['S_km'] for z in rows) for fn in [min,max]])


def paired(label,a,b):
    row=dict(comparison=label)
    for k in ['g0','S_km','C_s2','july_connection','mu_km3_s2']:
        row[k+'_A_over_B']=a[k]/b[k]
        row[k+'_ARA_A']=share(a[k],b[k])
    row['C_plus_S_minus_two']=row['S_km_ARA_A']+row['C_s2_ARA_A']-2
    return row


def run():
    OUT.mkdir(exist_ok=True)
    models=control()
    refs=surfaces()
    pairs=[paired('control_A_B',*models),paired('surface_Mercury_Mars',refs['Mercury'],refs['Mars'])]
    all_passes, excluded, report = [], [], {}
    for body in ['Mercury','Mars']:
        track=states(body)
        report[body]={}
        for n in [5,3]:
            group,failures=legs(body,n,track,refs[body])
            assert group, f'No usable passes for {body}'
            all_passes.extend(group)
            excluded.extend(failures)
            report[body][str(n)]=summarize(group)
    for n in ['5','3']:
        pairs.append(paired('orbit_medians_Mercury_Mars_'+n,report['Mercury'][n]['median'],
                            report['Mars'][n]['median']))
    save('orbits.csv',all_passes)
    save('pairs.csv',pairs)
    report['incomplete']=excluded
    report['sevres']=earth(refs['Earth']['S_km'])
    (OUT/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    for body in ['Mercury','Mars']:
        print(body,report[body]['5'])
    print('Incomplete',excluded)
    print(report['sevres'])


if __name__=='__main__':
    run()
