"""Retrospective Sun-Earth-Moon landmark check. No timestamp or epoch changes in the inputs."""
import argparse
import csv
import json
from functools import lru_cache
from io import StringIO
from itertools import accumulate
from math import acos, atan2, cos, degrees, dist, hypot, radians, sin, sqrt, tau
from statistics import fmean
from check import AU, RE, HERE, SPIN, FRACTION, states, location, after_angle, advance

# JPL Astrodynamic Parameters, geocentric and lunar GM, km^3/s^2.
MU = 4902.800118 / (398600.435507 + 4902.800118)
A = degrees(acos(1-.25))
B = degrees(acos(1-.50))
WIDTH = B-A
MID = (A+B)/2
N0 = 360*AU/(AU-359*RE)
MINUTES = SPIN/60
METHODS = {"quarter_half": MID, "centre45":45., "centre30":30.}

def deficit(turns):
    # The same conditional, circular two-tip rolling model as moving_parent.py.
    return 2-720*(AU/turns+RE)/(AU+RE)

def windows(mid):
    h=WIDTH/2
    return [(m-h,m+h) for m in (mid,180-mid,180+mid,360-mid)]

def combine(earth, moon):
    assert len(earth)==len(moon)
    for e,m in zip(earth, moon):
        assert e[0]==m[0]
        yield (e[0],e[1],*(tuple(x+MU*y for x,y in zip(u,v)) for u,v in zip(e[2:],m[2:])))

def observer(seq):
    angles=list(accumulate((advance(a[2],b[2]) for a,b in zip(seq,seq[1:])),initial=0.))
    assert all(a<b for a,b in zip(angles,angles[1:]))
    @lru_cache(maxsize=None)
    def crossing(theta):
        if theta==0:
            return 0.
        t=after_angle(angles,0,theta,seq)
        assert t is not None, theta
        return t
    def radius(theta):
        t=crossing(theta)*FRACTION
        i=int(t)
        p=location(seq[i],seq[i+1],t-i)
        return hypot(*p[:2])
    return crossing,radius,angles

def estimate(durations,fraction):
    # Only the time in the four strips is supplied, never the intervening gaps.
    return sum(durations)/fraction

def eight_radius_fraction(pairs):
    """Use just the 8 boundary radii. Assume a planar ellipse about the Sun at a focus."""
    (lo,hi),(lo2,hi2),(lo3,hi3),(lo4,hi4)=pairs
    # For r(theta)=p/(1+k(theta)), k(theta) is the signed projection of
    # the eccentricity vector. Difference over sum removes p.
    def projection(a,b):
        return (b[1]-a[1])/(b[1]+a[1])
    def components(a,opposite,mirror,mirror_opposite):
        x=projection(a,opposite)
        y=projection(mirror,mirror_opposite)
        theta=radians(a[0])
        return (x-y)/(2*cos(theta)),(x+y)/(2*sin(theta))
    p=components(lo,lo3,hi2,hi4)
    q=components(hi,hi3,lo2,lo4)
    ex,ey=(p[0]+q[0])/2,(p[1]+q[1])/2
    e=hypot(ex,ey)
    assert e<1
    axis=atan2(ey,ex)
    def phase(mark):
        nu=radians(mark[0])-axis
        E=atan2(sqrt(1-e*e)*sin(nu),e+cos(nu))
        return E-e*sin(E)
    return sum((phase(b)-phase(a))%tau for a,b in pairs)/tau

def geometry_weight(radii, mid):
    # T489A squared projected radius integrated against angle, on a uniform 1 degree grid
    # augmented by the observed endpoints. No number of daily records used as a weight.
    bands=windows(mid)
    angles=sorted(set(range(361)) | set(x for pair in bands for x in pair))
    wtotal,selected=0.,0.
    for a,b in zip(angles,angles[1:]):
        w=(radii[a]**2+radii[b]**2)*.5*radians(b-a)
        wtotal+=w
        if any(lo<=(a+b)/2<hi for lo,hi in bands):
            selected+=w
    return selected/wtotal

def verify_ellipse():
    """Compare the 8-point formula with numerical integration on known ellipses."""
    worst=0.
    for e,axis in ((.0167,radians(3)),(.27,radians(93)),(.5,radians(220))):
        def r(theta):
            return (1-e*e)/(1+e*cos(radians(theta)-axis))
        for mid in METHODS.values():
            bands=windows(mid)
            estimate=eight_radius_fraction([[(x,r(x)) for x in pair] for pair in bands])
            steps=4096
            area=sum(sum(r(a+(i+.5)*(b-a)/steps)**2 for i in range(steps))*radians(b-a)/steps
                     for a,b in bands)
            worst=max(worst,abs(estimate-area/(tau*sqrt(1-e*e))))
    assert worst<1e-8
    return worst

def verify_barycentre(seq):
    """Check the two input cuts against the separately tabulated JPL barycentre."""
    by_date={row[0]:row[2] for row in seq}
    discrepancies=[]
    for emb,sun in zip(states("../t317/emb_vectors.csv"),states("../t317/sun_vectors.csv"),strict=True):
        assert emb[0]==sun[0]
        if emb[0] in by_date:
            calculated=by_date[emb[0]]
            archive=[x-y for x,y in zip(emb[2],sun[2])]
            discrepancies.append(dist(calculated,archive))
    assert len(discrepancies)>1800 and max(discrepancies)<.001
    return dict(n=len(discrepancies),max_difference_km=max(discrepancies))

def one_orbit(frame,cycle,origin,observer_state):
    clock,radius,_=observer_state
    def read(x): return clock(origin+x)
    output=[]
    for method,mid in METHODS.items():
        w=windows(mid)
        durations=[read(hi)-read(lo) for lo,hi in w]
        plain=estimate(durations,4*WIDTH/360)
        pairs=[[(x,radius(origin+x)) for x in pair] for pair in w]
        partial=estimate(durations,eight_radius_fraction(pairs))
        radii={float(t):radius(origin+t) for t in range(361)}
        radii.update({x:r for pair in pairs for x,r in pair})
        area=estimate(durations,geometry_weight(radii,mid))
        # Stronger instantaneous 2 degree condition, integrated with varying distance.
        exact=sum((radii[i]/(radii[i]-359*RE)+radii[i+1]/(radii[i+1]-359*RE))/2 for i in range(360))
        # Compare with the complete interval only for scoring.
        truth=read(360)-read(0)
        row=dict(frame=frame,cycle=cycle,method=method,
                 **{f"strip_{i+1}_spins":v for i,v in enumerate(durations)},
                 estimate_spins=plain,eight_spins=partial,area_spins=area,actual_spins=truth,
                 eight_error_minutes=(partial-truth)*MINUTES,exact_variable_spins=exact,
                 error_minutes=(plain-truth)*MINUTES,area_error_minutes=(area-truth)*MINUTES,
                 estimated_excess_spins=plain-N0,actual_excess_spins=truth-N0,
                 estimated_deficit_deg=deficit(plain),actual_model_deficit_deg=deficit(truth))
        output.append(row)
    return output

def score(rows):
    def mae(key): return fmean(abs(r[key]) for r in rows)
    return dict(cycles=len(rows),direct_mean_spins=fmean(r["actual_spins"] for r in rows),
                mean_estimate_spins=fmean(r["estimate_spins"] for r in rows),
                mean_area_spins=fmean(r["area_spins"] for r in rows),
                mean_eight_spins=fmean(r["eight_spins"] for r in rows),
                eight_mae_minutes=mae("eight_error_minutes"),
                mean_variable_exact_spins=fmean(r["exact_variable_spins"] for r in rows),
                mean_eight_excess_spins=fmean(r["eight_spins"]-N0 for r in rows),
                mean_eight_deficit_deg=fmean(deficit(r["eight_spins"]) for r in rows),
                mae_minutes=mae("error_minutes"),area_mae_minutes=mae("area_error_minutes"),
                max_abs_minutes=max(abs(r["error_minutes"]) for r in rows),
                mean_excess_spins=fmean(r["estimated_excess_spins"] for r in rows),
                mean_actual_excess_spins=fmean(r["actual_excess_spins"] for r in rows),
                mean_estimated_shortfall_deg=fmean(r["estimated_deficit_deg"] for r in rows),
                mean_measured_model_shortfall_deg=fmean(r["actual_model_deficit_deg"] for r in rows),
                above_exact_2_count=sum(r["estimate_spins"]>N0 for r in rows))

def run():
    e=list(states("earth_sun_vectors.csv"))
    m=list(states("moon_earth_vectors.csv"))
    assert len(e)==len(m)==9498
    assert abs(deficit(N0))<1e-12
    assert abs(estimate([366*WIDTH/360]*4,4*WIDTH/360)-366)<1e-10
    for mid in METHODS.values():
        assert abs(eight_radius_fraction([[(x,AU) for x in ab] for ab in windows(mid)])-4*WIDTH/360)<1e-12
    result={"angle_a_deg":A, "angle_b_deg":B, "arc_fraction":4*WIDTH/360, "exact_2_spins":N0}
    rows=[]
    rays=observer(e)
    # Use the same Earth direction in both frames. Start at the first complete common
    # crossing, even if the barycentre is just ahead of the initial ray.
    emb=list(combine(e,m))
    result["ellipse_check_max_fraction_error"]=verify_ellipse()
    result["jpl_earth_moon_centre_check"]=verify_barycentre(emb)
    offset=advance(e[0][2],emb[0][2])
    bary=observer(emb)
    pair_start=1 if offset>0 else 0
    for frame,obs,shift in [("earth",rays,0.),("earth_moon_centre",bary,offset)]:
        start=1 if shift>0 else 0
        for k in range(start,26):
            rows.extend(one_orbit(frame,k,360*k-shift,obs))
        result[frame]={name:score([r for r in rows if r["frame"]==frame and r["method"]==name])
                       for name in METHODS}
    result["earth_same_cycles"]={name:score([r for r in rows if r["frame"]=="earth" and
                                 r["method"]==name and r["cycle"]>=pair_start]) for name in METHODS}
    example=one_orbit("earth","Jan2024",0,observer([r for r in e if r[0]>=2460310.5]))
    result["jan_2024"]=example[0]
    pairs=[(a,b) for a in rows if a["frame"]=="earth" and a["method"]=="quarter_half"
           for b in rows if b["frame"]=="earth_moon_centre" and b["cycle"]==a["cycle"] and b["method"]==a["method"]]
    deltas=[(a["actual_spins"]-b["actual_spins"])*MINUTES for a,b in pairs]
    result["earth_minus_barycentre_return_minutes"]=dict(n=len(deltas),signed_mean=fmean(deltas),
            mean_absolute=fmean(map(abs,deltas)),min=min(deltas),max=max(deltas))
    assert len(pairs)>=25
    assert abs(example[0]["actual_spins"]-366.25552)<.00001
    out=StringIO(newline="")
    writer=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows+example)
    return json.dumps(result,indent=2,allow_nan=False)+"\n",out.getvalue()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true",help="Refresh only the two local landmark result files")
    args=p.parse_args()
    results,annual=run()
    if args.write:
        (HERE/"landmarks.json").write_text(results,encoding="utf8")
        (HERE/"landmark_cycles.csv").write_text(annual,encoding="utf8")
    print(results,end="")
