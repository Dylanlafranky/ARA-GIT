"""Read-only check of G1 against ordinary radial and angular kinematics."""
from datetime import datetime
from pathlib import Path
from math import fsum, hypot, sqrt
import csv
from run import states

RESULTS = Path(__file__).resolve().parent / 'results'


def table(name):
    with (RESULTS / name).open(encoding='utf-8') as file:
        return list(csv.DictReader(file))


def cross(a,b):
    x,y,z = a
    r,s,t = b
    return y*t-z*s, z*r-x*t, x*s-y*r


def dot(a,b):
    return fsum(i*j for i,j in zip(a,b))


def check():
    june = []
    for q in table('orbits.csv'):
        if q['stencil'] != '5':
            continue
        a,b,d,h = [float(q[k]) for k in ['g0','g1','d_km','h_km']]
        radius = d/(sqrt(a/b)-1)
        held = a*(radius/(radius+h))**2
        june.append((abs(radius-float(q['S_km'])),abs(held-float(q['sphere_prediction']))))
    july = []
    for body in ['Mercury','Mars']:
        v = states(body,july=True)[1]  # Only the original velocity samples.
        for row in table('turn.csv'):
            if row['body'] != body or row['step_s'] != '10':
                continue
            elapsed = datetime.fromisoformat(row['tdb'])-datetime(2014,7,1)
            i = round(elapsed.total_seconds()/10)
            window = v[i-2:i+3]
            a = tuple(dot(z,[1,-8,0,8,-1])/120 for z in zip(*window))
            j = tuple(dot(z,[-1,16,-30,16,-1])/1200 for z in zip(*window))
            g = hypot(*a)
            h = cross(v[i],a)  # Along the local orbital normal for a central attraction.
            omega = dot(h,cross(a,j))/(hypot(*h)*g*g)
            r = (hypot(*h)/g)/omega
            dr = -dot(a,v[i])/g
            dg = dot(a,j)/g
            p = -(dg/g)/(dr/r)
            july.append((abs(r/1000-float(row['S_km'])),abs(p-float(row['p'])),
                         abs(g/r-float(row['C_s2']))))
    assert len(june) == len(july) == 13
    for month,rows,tols in [('June',june,[1e-8,1e-11]),('July',july,[1e-8,1e-10,1e-16])]:
        maxima = list(map(max,zip(*rows)))
        print(month,len(rows),'maximum absolute differences',maxima)
        assert all(x<tol for x,tol in zip(maxima,tols))


if __name__=='__main__':
    check()
