"""Score checks plus post-score questions. Run after sky.py. Python 3.10+."""
import json
import math
import sky


def expressed_in_first_range(records):
    return [sky.scale(v,1/sky.norm(records[0])) for v in records]


def ratios(record):
    return {k:record.get(k) for k in ['Q','matched_C_ratio','earth_moon_mass_ratio']}


def contrast():
    saved=json.loads((sky.OUT/'summary.json').read_text(encoding='utf8'))
    obs=sky.sky(2025)
    rows=sky.measures(obs)
    fitted=saved['fitted']
    moon=sky.read(2025,'moon')
    sun=sky.read(2025,'sun')
    # No physical radius or absolute angular width is used to construct this pair.
    # Keep the centre directions and the changes in each distance relative to its own start.
    x=expressed_in_first_range(moon)
    y=expressed_in_first_range(sun)
    raw=sky.fit(sky.prepare_vectors(x,y))
    actual=sky.norm(sun[0])/sky.norm(moon[0])
    relative_error=100*(raw['Q']/actual-1)
    result=dict(start_range_ratio_est=raw['Q'],start_range_ratio_actual=actual,
                start_range_error_pct=relative_error,earth_moon_mass_ratio=raw['earth_moon_mass_ratio'])
    assert abs(relative_error-saved['error_pct']['Q'])<0.001
    assert abs(raw['earth_moon_mass_ratio']/fitted['earth_moon_mass_ratio']-1)<1e-5
    # Only now identify where the true disc widths match. Use change relative to day one
    # to work out the distance ratio at the first match. No new fit at that time.
    for i in range(len(obs)-1):
        d0=obs[i][1]-obs[i][3]
        d1=obs[i+1][1]-obs[i+1][3]
        if d0*d1<0:
            f=d0/(d0-d1)
            result['first_equal_estimated_ratio']=raw['Q']*sum(w*sky.norm(y[j])/sky.norm(x[j])
                                                          for j,w in [(i,1-f),(i+1,f)])
            break
    # Remove every 7-sample window touching a width match within 1%.
    near=[abs(a/b-1)<=0.01 for u,a,v,b in obs]
    remaining=[r for r in rows if not any(near[r['i']-3:r['i']+4])]
    alt=sky.fit(remaining)
    result['excluding_near_matches']=dict(n=len(remaining),**ratios(alt))
    # Distinguish what is carried in the source motion from an imposed angular scale.
    # Doubling the adopted Moon width sine leaves the distance ratio unchanged.
    test=sky.fit(sky.measures(sky.calibrated(obs,2)))
    result['doubling_lunar_width_sine']=ratios(test)
    assert abs(test['Q']*2/fitted['Q']-1)<1e-5
    assert abs(test['matched_C_ratio']*8/fitted['matched_C_ratio']-1)<1e-5
    # Direct algebra at every snapshot. At a common angle strengths scale as L/B.
    L,B,E=(fitted[k] for k in ['L_s2','B_s2','E_s2'])
    c=L/B
    g=fitted['sun_moon_pull_ratio']
    result['moon_first_ARA_at_equality']=dict(width=1.,pull=sky.share(1,g),C=sky.share(c,1))
    result['nested_C_at_equality_sun_on_earth_as_one']=[1,c,E/B]
    angle=sky.matches(2025,obs,fitted)[0]['separation_deg']
    result['nested_C_earth_on_moon_to_sun_on_moon_first_match']=E/B*(1+fitted['lam']**2-
        2*fitted['lam']*math.cos(math.radians(angle)))**1.5
    for row in rows[::16]:
        i=row['i']
        v=sky.unit(moon[i])
        w=sky.unit(sun[i])
        diff=sky.add(sun[i],moon[i],-1)
        acc=sky.add(sky.scale(diff,sky.SUN_GM/sky.norm(diff)**3),
                    sun[i],-sky.SUN_GM/sky.norm(sun[i])**3)
        proj=sky.add(acc,v,-sky.dot(acc,v))
        f=sky.solar_basis(row['X'],row['Y'],row['t'],sky.MOON_RADIUS/sky.SUN_RADIUS)
        expected=sky.scale(sky.add(w,v,-sky.dot(w,v)),sky.SUN_GM/sky.SUN_RADIUS**3*f)
        assert sky.norm(sky.add(sky.scale(proj,1/sky.MOON_RADIUS),expected,-1))<1e-21
    for yr in (2025,2016):
        assert saved[str(yr)]['equal_events']==len(sky.matches(yr,sky.sky(yr),fitted))
    assert all(saved['tests'].values())
    return result


if __name__=='__main__':
    out=contrast()
    print(json.dumps(out,indent=2))
    (sky.OUT/'checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
