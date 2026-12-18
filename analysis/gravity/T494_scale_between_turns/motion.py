"""Estimate a length using two changes of direction. The inputs here are velocities and time only."""
import csv
from datetime import datetime
import gzip
import hashlib
import json

import numpy as np
from numpy.linalg import norm
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

from rosetta import HERE, NEW, PRIOR, ROSETTA

MISSIONS = ("Juno", "BepiColombo", *ROSETTA)


def read_vectors(tag, velocity=True):
    directory = NEW if tag.startswith(("Rosetta","Moon")) else PRIOR / "data"
    meta = json.loads((directory/(tag+".json")).read_text(encoding="utf8"))
    assert meta["center"] == (10 if tag.endswith("_Earth") else 399)
    target = 399 if tag.endswith("_Earth") else (301 if tag.startswith("Moon") else
             (-226 if tag.startswith("Rosetta") else {"Juno":-61,"BepiColombo":-121}[tag]))
    assert meta["target"] == target
    data = gzip.decompress((directory/(tag+".json.gz")).read_bytes())
    assert hashlib.sha256(data).hexdigest() == meta["sha256"]
    raw = json.loads(data)["result"].split("$$SOE")[1].split("$$EOE")[0]
    # Only convert one set of columns per read.
    cols = slice(5,8) if velocity else slice(2,5)
    values = np.asarray([row[cols] for row in csv.reader(raw.strip().splitlines())], float)
    assert values.shape == (meta["rows"],3) and np.isfinite(values).all()
    return datetime.fromisoformat(meta["start_tdb"]), np.arange(len(values))*meta["step_seconds"], values


def unit(x):
    return x/norm(x)


def estimate(t, speeds, te, earth_speeds, far=False):
    u = CubicSpline(t,speeds,extrapolate=False)
    V = CubicSpline(te,earth_speeds,extrapolate=False)
    speed = norm(speeds,axis=1)
    j = speed.argmin() if far else speed.argmax()
    if not 0 < j < len(t)-1:
        return dict(status="speed extremum outside window")
    local = brentq(lambda s: u(s) @ u(s,1), t[j-1],t[j+1])
    return project(t,u,V,lambda s: u(s,1),local)


def project(t,u,V,acceleration,local):
    power = np.sum(acceleration(t)*V(t),axis=1)
    ix = np.flatnonzero(np.signbit(power[1:]) != np.signbit(power[:-1]))
    roots = [brentq(lambda s: V(s) @ acceleration(s),t[k],t[k+1]) for k in ix]
    if not roots:
        return dict(crossings=0, status="no exchange crossing")
    exchange = min(roots, key=lambda s: abs(s-local))
    p = -unit(acceleration(local))    # estimated outward direction at the local event
    axis = unit(V(exchange))          # Earth's direction at the exchange event
    span = exchange-local
    delta = u.integrate(local,exchange)
    dot = p @ axis
    if abs(dot)<1e-10:
        return dict(crossings=len(roots), status="degenerate projection")
    r0 = -(delta @ axis)/dot
    r1 = norm(r0*p + delta)
    return dict(status="ok", crossings=len(roots), t_speed_s=local, t_exchange_s=exchange,
                gap_s=span, speed_km_s=norm(u(local)), projection=dot,
                displacement_km=norm(delta), projected_km=delta @ axis,
                estimated_km=r0, estimated_exchange_km=r1,
                estimated_growth=r1/r0, speed_times_gap_km=abs(span)*norm(u(local)),
                straight_km=-(u(local) @ axis)*span/dot)


def predict():
    rows = []
    for m in MISSIONS:
        epoch,t,v = read_vectors(m)
        t0,te,V = read_vectors(m+"_Earth")
        assert t0 == epoch and t[-1] == te[-1] and np.all(np.diff(t)==10)
        for k in (1,3,6):
            result = estimate(t[::k],v[::k],te,V)
            rows.append(dict(mission=m,spacing_s=k*10,**result))
    return rows


def write(name,rows):
    with (HERE / name).open("w",encoding="utf8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in rows for k in row)),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__=="__main__":
    rows=predict()
    write("estimates.csv",rows)
    for r in rows[::3]:
        print(r)

