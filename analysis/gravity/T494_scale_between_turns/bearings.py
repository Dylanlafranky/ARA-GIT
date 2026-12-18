"""T494B. Which information is supplied by the exchange event?"""
import csv

import numpy as np
from numpy.linalg import norm
from scipy.interpolate import CubicSpline

from motion import HERE, read_vectors, unit, write


def distances(mission, first, second):
    _,t,speeds = read_vectors(mission)
    _,te,outer = read_vectors(mission+"_Earth")
    u = CubicSpline(t,speeds,extrapolate=False)
    V = CubicSpline(te,outer,extrapolate=False)
    p = -unit(u(first,1))
    def trial(last):
        q = -unit(u(last,1))
        axis = unit(V(last))
        D = u.integrate(first,last)
        single = -(D @ axis)/(p @ axis)
        # R0 p + D = R1 q. For nonparallel directions find the closest intersection.
        lengths, _, rank, _ = np.linalg.lstsq(np.column_stack((p,-q)),-D,rcond=None)
        assert rank==2
        return single, lengths[0], norm(lengths[0]*p+D-lengths[1]*q), axis @ q
    zero,full,miss,cosine=trial(second)
    fixed,paired,miss2,cosine2=trial(first+600)
    assert abs(cosine)<1e-9
    row=dict(mission=mission, handover=zero, both_at_handover=full, miss_at_handover_km=miss,
             fixed=fixed, both_at_fixed=paired, miss_at_fixed_km=miss2, fixed_projection=cosine2)
    for key,dx in (("early10",-10),("early1",-1),("late1",1),("late10",10)):
        row[key]=trial(second+dx)[0]
    return row


def check(predictions,scores):
    output=[]
    for pred,ref in zip(predictions,scores, strict=True):
        if int(pred["spacing_s"]) != 10 or pred["status"]!="ok":
            continue
        assert pred["mission"]==ref["mission"] and int(ref["spacing_s"])==10
        row=distances(pred["mission"],float(pred["t_speed_s"]),float(pred["t_exchange_s"]))
        assert abs(row["handover"]-float(pred["estimated_km"]))<1e-8
        for k in ("handover","both_at_handover","fixed","both_at_fixed",
                  "early10","early1","late1","late10"):
            row[k+"_error_pct"]=100*(row[k]/float(ref["reference_km"])-1)
        row["remaining_strength_pct"]=100/float(ref["change_reference"])**3
        output.append(row)
    return output


if __name__=="__main__":
    with (HERE/"estimates.csv").open(encoding="utf8") as f:
        estimates=list(csv.DictReader(f))
    with (HERE/"comparison.csv").open(encoding="utf8") as f:
        scores=list(csv.DictReader(f))
    rows=check(estimates,scores)
    write("bearings.csv",rows)
    for item in rows:
        print(item["mission"],{k:round(v,5) for k,v in item.items() if k.endswith("pct")})

