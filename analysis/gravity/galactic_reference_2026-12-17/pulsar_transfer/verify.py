"""Independent vector calculation, sensitivity checks and solar comparison."""
import itertools
import json
import sys
from collections import Counter
from math import cos, sin, radians, fsum, hypot, isclose
from statistics import median
import transfer as test

OUT = test.HERE/'results'
sys.path.insert(0, str(test.HERE.parents[1]/'earth_moon_sun_2026-12-17'))
from velocity_triangle import states
from sky import SUN_GM, EARTH_GM, MOON_GM


def vector_models(r):
    # Coordinates in kpc relative to Galactic centre. The Sun lies at (-R0,0,0).
    b, l = radians(r['GB']), radians(r['GL'])
    n = (cos(l)*cos(b), sin(l)*cos(b), sin(b))
    sun = (-test.R0, 0, 0)
    target = tuple(s+z*r['DIST'] for s,z in zip(sun,n))
    out = {}
    for name in ('same_C', 'point', 'sphere', 'plane', 'disc'):
        def at(pos):
            flat = name in ('plane', 'disc')
            radius = hypot(*pos[:2]) if flat else hypot(*pos)
            p = {'same_C': -1, 'point': 2}.get(name, 1)
            v = [-test.A0*(test.R0/radius)**p * x/radius for x in pos]
            if flat:
                v[2] = 0.
                if name=='disc':
                    z = pos[2]
                    v[2] = -test.TO_MM_YR * test.C_LIGHT * 1.08e-19 * (0.58*z+1.25*z/hypot(z,.18))
            return v
        out[name] = fsum((a-b)*z for a,b,z in zip(at(target), at(sun), n))
    return out


def checks():
    raw = test.load()
    rows = test.predict(raw)
    diffs = [abs(r[k]-v) for p,r in zip(raw,rows) for k,v in vector_models(p).items()]
    assert max(diffs) < 1e-12
    assert isclose(test.A0, test.C0*test.R0*test.KPC_M*test.TO_MM_YR)
    assert abs(test.fields(0.,0.,1.)['sphere']-test.A0/(test.R0-1))<1e-12
    assert abs(test.fields(180.,0.,1.)['sphere']-test.A0/(test.R0+1))<1e-12
    assert test.fields(90.,0.,1.)['sphere']<0
    sensitivity = {}
    for n in (1,2):
        outcomes = Counter()
        failures = []
        total = 0
        for omit in itertools.combinations(range(len(rows)), n):
            keep = [r.copy() for i,r in enumerate(rows) if i not in omit]
            for r in keep:
                r['other_median'] = median(s['observed'] for s in keep if s is not r)
            scores = test.compare(keep)
            outcomes.update(m for m in test.MODELS if scores[m]['screen'])
            if n==1 and not scores['disc']['screen']:
                failures.append(rows[omit[0]]['name'])
            total += 1
        sensitivity[n] = dict(combinations=total, passed={k:outcomes[k] for k in test.MODELS})
        if n==1:
            sensitivity[n]['disc_fails_when_omitted'] = failures
    strong = []
    for r, row in zip(raw,rows):
        if abs(row['observed'])<2*row['sigma']:
            continue
        tests = [test.clock(r, offset) for offset in (-1,0,1)]
        strong.append(dict(name=r['NAME'], observed=row['observed'], sigma=row['sigma'],
                        sphere=row['sphere'], disc=row['disc'],
                        disc_signs_match_at_3_distances=[p['observed']*p['disc']>0 for p in tests],
                        disc_errors_over_sigma=[(p['observed']-p['disc'])/row['sigma'] for p in tests]))
    hulse = next(r for r in raw if r['NAME']=='B1913+16')
    example = [test.clock(hulse, (d-hulse['DIST'])/hulse['DIST_ERR'])
               for d in (3.4,4.1,4.167,5.382,6.1,9.8)]
    return dict(vector_max_difference=max(diffs), omissions=sensitivity, strong=strong, B1913=example)


def lunar(year, width):
    """Signed apparent change in internal force after removing the mutual point masses."""
    moon, sun = states(year,'moon'), states(year,'sun')
    coeff, den = {5: ((1,-8,0,8,-1),12), 7: ((-1,9,-45,0,45,-9,1),60)}[width]
    k = width//2
    out = []
    for i in range(k,len(moon)-k):
        r,s = moon[i][0],sun[i][0]
        m, S = hypot(*r),hypot(*s)
        u = fsum(x*y for x,y in zip(r,s))/(m*S)
        q = m/S
        scale = SUN_GM/S**3*m
        vel = [moon[i+j-k][1] for j in range(width)]
        along = fsum(c*fsum(v*z for v,z in zip(r,w))/m for c,w in zip(coeff,vel))/(den*21600)
        residual = (along+(EARTH_GM+MOON_GM)/m**2)/scale
        D2 = 1+q*q-2*q*u
        flat = ((u-q)/D2-u)/q
        point = ((u-q)/D2**1.5-u)/q
        # Independent direct solar acceleration difference in km/s^2.
        delta = tuple(a-b for a,b in zip(s,r))
        direct = SUN_GM*fsum((a/hypot(*delta)**3-b/S**3)*v/m for a,b,v in zip(delta,s,r))
        assert abs(direct/scale-point)<1e-10
        out.append(dict(year=year, hours_tdb=6*i, x=1-u, q=q, residual=residual, flat=flat,
                        point=point, linear=3*u*u-1, Cd_km_s2=scale))
    different = [r for r in out if r['flat']*r['point']<0]
    def compare(subset):
        return dict(n=len(subset), **{name:dict(median_error=median(abs(r['residual']-r[name]) for r in subset),
                same_sign=sum(r['residual']*r[name]>0 for r in subset)) for name in ('point','flat','linear')})
    if width==5:
        test.write_csv(f'lunar_{year}.csv', out)
    return dict(all=compare(out), opposite_predictions=compare(different))


def main():
    test.main()
    report = checks()
    report['lunar'] = {f'{y}_{k}':lunar(y,k) for y in (2016,2025) for k in (5,7)}
    (OUT/'checks.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf8')
    print(report['omissions'])
    for key,v in report['lunar'].items():
        print(key,v)


if __name__=='__main__':
    main()
