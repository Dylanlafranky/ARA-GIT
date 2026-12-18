"""Transfer check at the three previously studied lunar apogees."""
import csv
from datetime import datetime, timedelta
import numpy as np
from numpy.linalg import norm
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

from motion import HERE, estimate, project, read_vectors, unit, write
from compare import data
from fetch_moon import DATES

EARLIER=HERE.parent/"earth_moon_sun_2026-12-17"
SUN_GM=1.32712440041279419e11


def nearest_root(t,fun,target):
    y=np.array([fun(ti) for ti in t])
    ix=np.flatnonzero(np.signbit(y[1:])!=np.signbit(y[:-1]))
    if not len(ix):
        return None
    return min((brentq(fun,t[i],t[i+1]) for i in ix),key=lambda v:abs(v-target))


def radial_match(epoch,r,S,day):
    errors=[]
    with (EARLIER/"data"/("minute_"+day+".csv")).open(encoding="utf8") as f:
        for row in csv.DictReader(f):
            t=(datetime.fromisoformat(row["tdb"])-epoch).total_seconds()
            if t%600==0:
                errors.append([norm(r(t))-float(row["moon_km"]),norm(S(t))-float(row["sun_km"])])
    return len(errors),np.max(np.abs(errors),axis=0)


def calculate(day):
    tag="Moon"+day[:4]
    _,t,U=read_vectors(tag)
    _,te,W=read_vectors(tag+"_Earth")
    pred=estimate(t,U,te,W,far=True)
    # Position data below this line supply the reference and an expressly non-blind diagnostic.
    epoch,t,r=data(tag)
    _,_,S=data(tag+"_Earth")
    mid=t[len(t)//2]
    high=nearest_root(t,lambda s:r(s) @ r(s,1),mid)
    assert norm(r(high))>max(norm(r(high-600)),norm(r(high+600)))
    ratio=nearest_root(t,lambda s:S(s) @ S(s,1)/norm(S(s))**2-r(s) @ r(s,1)/norm(r(s))**2, high)
    exchange=nearest_root(t,lambda s:r(s) @ S(s,1),high)
    n,matched=radial_match(epoch,r,S,day)
    item=dict(day=day,common_epochs=n,moon_max_diff_m=1000*matched[0],sun_max_diff_m=1000*matched[1],
              high_tdb=str(epoch+timedelta(seconds=float(high))),max_radius_km=norm(r(high)),
              ratio_minus_high_min=(ratio-high)/60,exchange_minus_high_min=(exchange-high)/60,
              scale_at_turn=norm(S(ratio))/norm(r(ratio)),
              rate_ratio_at_turn=(unit(S(ratio)) @ S(ratio,1))/(unit(r(ratio)) @ r(ratio,1)),status=pred["status"])
    if pred["status"]=="ok":
        speed_t=pred["t_speed_s"]
        item.update(speed_min_minus_high_min=(speed_t-high)/60, detected_gap_min=pred["gap_s"]/60,
                    exchange_error_s=pred["t_exchange_s"]-exchange,projection=pred["projection"],
                    estimated_km=pred["estimated_km"],reference_at_speed_min_km=norm(r(speed_t)),
                    error_at_speed_min_pct=100*(pred["estimated_km"]/norm(r(speed_t))-1),
                    error_at_high_pct=100*(pred["estimated_km"]/norm(r(high))-1))
    u=CubicSpline(t,U)
    V=CubicSpline(te,W)
    def sun(x):
        return -SUN_GM*x/norm(x,axis=-1,keepdims=True)**3
    def corrected(s):
        return u(s,1)-(sun(S(s)+r(s))-sun(S(s)))
    turn=nearest_root(t,lambda s:u(s) @ corrected(s),mid)
    diag=project(t,u,V,corrected,turn)
    if diag["status"]=="ok":
        item.update(corrected_local_offset_s=turn-high,corrected_exchange_offset_s=diag["t_exchange_s"]-exchange,
                    corrected_km=diag["estimated_km"],corrected_error_pct=100*(diag["estimated_km"]/norm(r(high))-1))
    return item


if __name__=="__main__":
    rows=[calculate(d) for d in DATES]
    write("moon.csv",rows)
    for r in rows:
        print(r)

