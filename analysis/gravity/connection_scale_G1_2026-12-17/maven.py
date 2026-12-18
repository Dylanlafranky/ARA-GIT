"""Transfer the Mars correction to MAVEN. Fix every estimate before distance scoring."""
import json
import math
from statistics import median
from datetime import datetime,timedelta
from run import read_track, DATA, OUT, save, DT, pull, percent
from turn import recover
from shape import pole_at, distort, J2

START=datetime(2016,6,1)
JD=2451544.5+(START-datetime(2000,1,1)).days


def correct(window, jd):
    q,state=recover(window,DT)
    r,v=state[:3],state[3:]
    pole=pole_at(jd)
    # The trial gravitational parameter is only a multiplier. This value gives unit
    # monopole acceleration at the inferred radial distance, in SI.
    norm=math.hypot(*r)**2
    b,dp=distort(r,v,pole,norm,J2,0.01)
    check=distort(r,v,pole,2*norm,J2,0.01)
    assert max(abs(b-check[0]),abs(dp-check[1]))<1e-8
    return dict(S_km=q['S_km'], p=q['p'], predicted_bias_pct=100*b,
                corrected_km=q['S_km']/(1+b), corrected_p=q['p']-dp)


def prepare(v):
    estimates=[]
    errors=[]
    previous=pull(v,2,5)
    for i in range(3,len(v)-2):
        current=pull(v,i,5)
        if (current<2.5)!=(previous<2.5):
            t=(START+timedelta(seconds=i*DT)).isoformat()
            label='falling pull' if current<2.5 else 'rising pull'
            try:
                estimate=correct(v[i-2:i+3],JD+i*DT/86400)
                estimates.append(dict(sample=i,tdb=t,branch=label,**estimate))
            except ValueError as e:
                errors.append([t,label,str(e)])
        previous=current
    return estimates,errors


def score(rows):
    if not rows:
        return {'n':0}
    wins=sum(r['after_pct']<r['before_pct'] for r in rows)
    before=median(r['before_pct'] for r in rows)
    after=median(r['after_pct'] for r in rows)
    return dict(n=len(rows),improved=wins,median_before_pct=before,median_after_pct=after,
                median_abs_p_shift=median(abs(r['p']-2) for r in rows),
                median_abs_corrected_p_shift=median(abs(r['corrected_p']-2) for r in rows),
                passed=after<before and 2*wins>len(rows))


def run():
    OUT.mkdir(exist_ok=True)
    r,v=read_track(DATA/'maven','Mars',JD)
    estimates,errors=prepare(v)
    save('maven_estimates.csv',estimates)
    rows=[]
    for e in estimates:
        actual=r[e['sample']]/1000
        rows.append(dict(**e, range_km=actual, before_pct=percent(e['S_km'],actual),
                         after_pct=percent(e['corrected_km'],actual)))
    save('maven.csv',rows)
    report={'pooled':score(rows),'excluded':errors}
    for label in ['falling pull','rising pull']:
        report[label]=score([z for z in rows if z['branch']==label])
    print(report)
    (OUT/'maven.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    run()
