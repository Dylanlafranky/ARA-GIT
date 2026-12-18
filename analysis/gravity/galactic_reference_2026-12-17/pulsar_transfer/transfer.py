"""Test fixed Galactic fields on binary clocks. See PLAN.md. No parameter fit."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from galactic_reference import C_LIGHT, KPC_M, galactic_cut

YEAR = 365.25 * 86400
TO_MM_YR = 1000 * YEAR
R0, V0 = 8.15, 236
C0, G0, _, _, _ = galactic_cut(R0, V0, 0.15, 7, 0.45)
A0 = G0 * TO_MM_YR
MODELS = ('shared', 'other_median', 'same_C', 'point', 'sphere', 'plane', 'disc')


def load():
    raw = (HERE / 'data' / 'binary_only.csv').read_bytes().replace(b'\r\n', b'\n').strip()+b'\n'
    assert hashlib.sha256(raw).hexdigest() == 'b25a2ea8fa5c399ce0627496999d52956254a0edf2991d05b65e96fbb9432d1c'
    original = (raw+b'\n').replace(b'\n', b'\r\n')
    assert hashlib.sha1(b'blob %d\0' % len(original)+original).hexdigest() == 'db71bfb53b9ef4981bf01bef4dae5307cf083af3'
    reader = csv.DictReader(io.StringIO(raw.decode('ascii')))
    units = next(reader)
    assert units['ALOS_PB'] == '(mm/s/yr)' and units['DIST'] == '(kpc)'
    rows = list(reader)
    for row in rows:
        for col in ('GL', 'GB', 'DIST', 'DIST_ERR', 'ALOS_PB', 'ALOS_PB_ERR', 'PB', 'PMTOT'):
            row[col] = float(row[col])
            assert math.isfinite(row[col])
        assert row['DIST'] > row['DIST_ERR'] > 0 and row['ALOS_PB_ERR'] > 0
    assert len(rows) == len(set(r['NAME'] for r in rows)) == 26
    return rows


def fields(lon, lat, d, R=R0, V=V0):
    """LOS equals dot(n, a_binary - a_sun). Quantities in mm/s per Julian year."""
    l, b = map(math.radians, (lon, lat))
    u, v, w = math.cos(l)*math.cos(b), math.sin(l)*math.cos(b), math.sin(b)
    q = d/R
    D2 = 1+q*q-2*q*u
    a = (1000*V)**2/(R*KPC_M)*TO_MM_YR
    flat = a*q*(2*u*u-1-q*u)/D2
    point = a*((u-q)/D2**1.5-u)
    # Keep only the in-plane displacement for the planar circular field.
    p = u*u+v*v
    plane = a*((u-q*p)/(1-2*q*u+q*q*p)-u)
    z = d*w
    vertical = -C_LIGHT*TO_MM_YR*1.08e-19*z*(0.58+1.25/math.sqrt(z*z+0.0324))*w
    return dict(x=1-u, q=q, z_kpc=z, angle_deg=math.degrees(math.acos(u)),
                shared=0.0, same_C=-q*a, point=point, sphere=flat, plane=plane,
                vertical=vertical, disc=plane+vertical)


def clock(r, change=0.0):
    """Vary the transverse correction with the same distance used in the field."""
    d = r['DIST'] + change*r['DIST_ERR']
    pm = r['PMTOT']*math.pi/(180*3600*1000*YEAR)
    # ALOS_PB is the published central value. Recompute only the difference in
    # the Shklovskii term, avoiding rounded Pdot and intrinsic decay values.
    y = r['ALOS_PB'] - pm**2 * (d-r['DIST'])*KPC_M*TO_MM_YR
    return dict(name=r['NAME'], longitude=r['GL'], latitude=r['GB'], d_kpc=d,
                observed=y, sigma=r['ALOS_PB_ERR'], **fields(r['GL'], r['GB'], d))


def predict(raw, change=0.0):
    rows = [clock(r, change) for r in raw]
    for r in rows:
        r['other_median'] = median(s['observed'] for s in rows if s is not r)
    return rows


def score(rows, name):
    errors = [abs(r[name]-r['observed']) for r in rows]
    scaled = [a/r['sigma'] for a, r in zip(errors, rows)]
    strong = [r for r in rows if abs(r['observed']) >= 2*r['sigma']]
    return dict(n=len(rows), median_abs=median(errors), mean_abs=sum(errors)/len(rows),
                beats_shared=sum(err < abs(r['observed']) for err,r in zip(errors,rows)),
                sign_matches=sum(r['observed']*r[name] > 0 for r in rows) if name!='shared' else None,
                strong_n=len(strong), strong_sign=sum(r['observed']*r[name] > 0 for r in strong)
                if name!='shared' else None, within_1=sum(x<=1 for x in scaled),
                within_2=sum(x<=2 for x in scaled), median_abs_over_sigma=median(scaled))


def compare(rows):
    out = {name:score(rows, name) for name in MODELS}
    for name, item in out.items():
        item['screen'] = (item['median_abs'] < min(out['other_median']['median_abs'],
                                                    out['shared']['median_abs'])
                          and item['beats_shared'] > len(rows)/2)
    out['disc_beats_sphere'] = sum(abs(r['disc']-r['observed']) < abs(r['sphere']-r['observed'])
                                   for r in rows)
    return out


def write_csv(name, rows):
    with (HERE/'results'/name).open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    raw = load()
    rows = predict(raw)
    low, high = predict(raw, -1), predict(raw, 1)
    detail = []
    for r, a, b in zip(rows, low, high):
        item = dict(name=r['name'])
        for model in ('sphere', 'disc'):
            for key, row in [('lower', a), ('central', r), ('upper', b)]:
                item[model+'_'+key+'_residual'] = row['observed']-row[model]
        detail.append(item)
    summary = dict(R0_kpc=R0, V0_km_s=V0, C0_s2=C0, a0_mm_s_yr=A0,
                   full=compare(rows), high_latitude=compare([r for r in rows if abs(r['latitude'])>=30]),
                   low_latitude=compare([r for r in rows if abs(r['latitude'])<30]),
                   north=compare([r for r in rows if r['latitude']>=0]),
                   south=compare([r for r in rows if r['latitude']<0]),
                   all_lower_distances=compare(low), all_upper_distances=compare(high))
    (HERE/'results').mkdir(exist_ok=True)
    write_csv('predictions.csv', rows)
    write_csv('distance_check.csv', detail)
    (HERE/'results'/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n',encoding='utf8')
    print(json.dumps(summary['full'],indent=2))


if __name__ == '__main__':
    main()
