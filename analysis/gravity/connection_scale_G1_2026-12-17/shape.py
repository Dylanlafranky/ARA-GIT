"""After scoring, investigate Mars using its saved positions and an external oblate field."""
from datetime import datetime
import csv
import math
import gzip
from statistics import median
from run import DATA, OUT, DT, save
from turn import START, dot, plus, resolve

RREF = 3396000.0
J2 = 1.9566e-3


def pole_at(jd):
    T=(jd-2451545.0)/36525.0
    ra=math.radians(317.68143-0.1061*T)
    dec=math.radians(52.88650-0.0609*T)
    return (math.cos(dec)*math.cos(ra),math.cos(dec)*math.sin(ra),math.sin(dec))


def field(r, pole, mu, j2):
    R = math.hypot(*r)
    n = tuple(x/R for x in r)
    u = dot(n,pole)
    eps = 1.5*j2*(RREF/R)**2
    return tuple(mu/R**2*(-x+eps*((5*u**2-1)*x-2*u*z)) for x,z in zip(n,pole))


def distort(r,v,pole,mu,j2,dt):
    a = field(r,pole,mu,j2)
    am = field(plus(r,v,-dt),pole,mu,j2)
    ap = field(plus(r,v,dt),pole,mu,j2)
    j = tuple((b-a0)/(2*dt) for a0,b in zip(am,ap))
    recovered,_ = resolve(v,a,j)
    return recovered['S_km']*1000/math.hypot(*r)-1,recovered['p']-2


def run():
    with (DATA/'planets.csv').open(encoding='utf-8') as f:
        mu = float(next(z for z in csv.DictReader(f) if z['body']=='Mars')['mu_km3_s2'])*1e9
    with (OUT/'turn.csv').open(encoding='utf-8') as f:
        passes = [z for z in csv.DictReader(f) if z['body']=='Mars' and z['step_s']=='10']
    with gzip.open(DATA/'july'/'Mars.csv.gz','rt',encoding='ascii') as f:
        tab = list(csv.reader(f))[1:]
    rows=[]
    for z in passes:
        i=int((datetime.fromisoformat(z['tdb'])-START).total_seconds()/DT)
        rec=tab[i]
        pole=pole_at(float(rec[0]))
        r=tuple(float(x)*1000 for x in rec[1:4])
        v=tuple(float(x)*1000 for x in rec[4:7])
        assert math.isclose(math.hypot(*r)/1000,float(z['range_km']),abs_tol=1e-8)
        assert max(map(abs,distort(r,v,pole,mu,0,0.01)))<1e-8
        ds,dp=distort(r,v,pole,mu,J2,0.01)
        test=distort(r,v,pole,mu,J2,0.005)
        assert abs(ds-test[0])<1e-8 and abs(dp-test[1])<1e-8
        os=float(z['S_km'])/float(z['range_km'])-1
        op=float(z['p'])-2
        rows.append(dict(tdb=z['tdb'], observed_range_shift_pct=100*os, model_range_shift_pct=100*ds,
                         residual_range_pct=100*(os-ds),observed_p_shift=op,model_p_shift=dp,
                         residual_p=op-dp))
    save('mars_shape.csv',rows)
    for a,b,c in [('observed_range_shift_pct','model_range_shift_pct','residual_range_pct'),
                  ('observed_p_shift','model_p_shift','residual_p')]:
        print(a, 'medians obs, J2, |residual|',median(q[a] for q in rows),
              median(q[b] for q in rows),median(abs(q[c]) for q in rows),
              'closer',sum(abs(q[c])<abs(q[a]) for q in rows),'of',len(rows))


if __name__=='__main__':
    run()
