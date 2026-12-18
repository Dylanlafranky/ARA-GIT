"""Only this second stage opens the distance columns to check the predictions."""
import csv

import numpy as np
from numpy.linalg import norm
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq

from motion import HERE, MISSIONS, read_vectors, unit, write


def data(tag):
    epoch,t,p=read_vectors(tag,False)
    start,t2,v=read_vectors(tag,True)
    assert start==epoch and np.array_equal(t,t2)
    return epoch,t,CubicHermiteSpline(t,p,v,extrapolate=False)


def events(mission):
    epoch,t,r=data(mission)
    base,te,s=data(mission+"_Earth")
    assert epoch==base and te[0]==t[0] and te[-1]==t[-1]
    k=norm(r(t),axis=1).argmin()
    assert 0<k<len(t)-1
    closest=brentq(lambda x: r(x) @ r(x,1), t[k-1],t[k+1])
    projected=np.sum(r(t)*s(t,1),axis=1)
    changes=np.flatnonzero(np.signbit(projected[1:])!=np.signbit(projected[:-1]))
    crossings=[brentq(lambda x: s(x,1) @ r(x), t[i],t[i+1]) for i in changes]
    exchange=min(crossings,key=lambda x:abs(x-closest)) if crossings else None
    return t,r,s,closest,exchange


def quotient(a,b):
    return a/b if b else np.nan


def old_rule(mission,track,craft=False):
    """The cut with Earth shared directly matches the earlier Earth-Moon-Sun construction."""
    t,r,S,power_local,power_exchange=track
    def states(x):
        inner=r(x)
        outer=S(x)+inner if craft else S(x)
        outer_v=S(x,1)+r(x,1) if craft else S(x,1)
        return norm(outer),norm(inner),unit(outer) @ outer_v,unit(inner) @ r(x,1)
    def residual(x):
        s,d,vs,vd=states(x)
        return vs/s-vd/d
    def position(x):
        s,d,_,_=states(x)
        return s/d
    def radial(x):
        _,_,vs,vd=states(x)
        return quotient(vs,vd)
    def average(l,r):
        a,b=states(l),states(r)
        return quotient(b[0]-a[0],b[1]-a[1])
    turn=brentq(residual,power_local-60,power_local+60,xtol=1e-12)
    top=position(turn)
    assert top>position(turn-1) and top>position(turn+1)
    level=top/2
    first=brentq(lambda x: position(x)-level,t[0],turn)
    last=brentq(lambda x: position(x)-level,turn,t[-1])
    x,y=states(first),states(last)
    when=power_exchange
    return dict(mission=mission,common="craft" if craft else "Earth",
                turn_gap_s=turn-power_local,exchange_gap_s=when-power_local if when else "",
                scale_at_turn=top,rate_ratio_at_turn=radial(turn),
                rate_ratio_minus_one_s=radial(turn-1),rate_ratio_plus_one_s=radial(turn+1),
                scale_at_exchange=position(when) if when else "",
                rate_ratio_at_exchange=radial(when) if when else "",
                matched_scale=level,outer_change_km=y[0]-x[0],inner_change_m=1000*(y[1]-x[1]),
                net_change_ratio=average(first,last),
                rounded_net_ratio=average(round(first/10)*10,round(last/10)*10))


def score(estimate,track):
    t,r,S,t0,t1=track
    radius=norm(r(t0))
    out=dict(mission=estimate["mission"],spacing_s=estimate["spacing_s"],
             status=estimate["status"],reference_km=radius,
             exchange_gap_min=(t1-t0)/60 if t1 else "")
    if estimate["status"]!="ok":
        return out
    f=lambda k: float(estimate[k])
    recovered=f("estimated_km")
    reference=norm(S(t0))
    out.update(estimate_km=recovered,length_error_km=recovered-radius,
               error_pct=100*(recovered/radius-1),
               speed_times_gap_error_pct=100*(f("speed_times_gap_km")/radius-1),
               straight_error_pct=100*(f("straight_km")/radius-1),
               speed_peak_offset_s=f("t_speed_s")-t0,
               exchange_offset_s=f("t_exchange_s")-t1 if t1 else "",
               estimated_gap_min=f("gap_s")/60,
               scale_from_reference_sun=reference/recovered,scale_reference=reference/radius,
               change_factor=f("estimated_growth"),change_reference=norm(r(t1))/radius if t1 else "",
               first_to_second_km=norm(r(t1))-radius if t1 else "")
    return out


def compare(estimates):
    tracks={m:events(m) for m in MISSIONS}
    scores=[score(row,tracks[row["mission"]]) for row in estimates]
    old=[old_rule(m,tracks[m],craft) for m in MISSIONS for craft in (False,True)]
    return scores,old


if __name__=="__main__":
    with (HERE/"estimates.csv").open(encoding="utf8") as f:
        rows=list(csv.DictReader(f))
    scores,old=compare(rows)
    write("comparison.csv",scores)
    write("same_rule.csv",old)
    for item in scores[::3]:
        print(item)
    for item in old:
        print(item["mission"],item["common"],"ratio turn in seconds",item["turn_gap_s"],
              "scale",item["scale_at_turn"],"from velocity",item["rate_ratio_at_turn"])

