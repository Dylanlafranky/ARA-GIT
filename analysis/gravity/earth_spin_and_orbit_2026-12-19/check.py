"""Solar angle per Earth spin. Read-only by default. Standard library, Python 3.10+."""
import argparse
import csv
import json
from bisect import bisect_left
from math import atan2, degrees, dist, hypot, pi, tau
from pathlib import Path
from statistics import correlation, fmean

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "phi_calibration" / "data" / "t308"
# JPL Astrodynamic Parameters, Planetary Physical Parameters, NASA Moon Fact Sheet.
DAY = 86400.0
SPIN = 86164.09054
YEAR = 365.25636
AU = 149597870.7
RE = 6378.1366
RM = 1737.4
LUNAR_RADIUS = 384400.0
MONTH = 27.3217
FRACTION = SPIN / DAY

def states(filename):
    with (DATA/filename).open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            p = tuple(float(row[k+"_km"]) for k in "xyz")
            v = tuple(float(row["v"+k+"_km_s"]) for k in "xyz")
            yield float(row["jd_tdb"]), row["calendar_tdb"][5:16], p, v

def advance(p, q):
    """Signed ecliptic longitude increment in degrees, for steps shorter than half a lap."""
    return degrees(atan2(p[0]*q[1]-p[1]*q[0], p[0]*q[0]+p[1]*q[1]))

def location(a, b, t):
    """Cubic Hermite position at fraction t of a one-day TDB interval."""
    return tuple((1-t)**2*(1+2*t)*x + t*(1-t)**2*DAY*u +
                 t*t*(3-2*t)*y + t*t*(t-1)*DAY*v
                 for x,u,y,v in zip(a[2],a[3],b[2],b[3]))

def after_angle(track, start, target, states):
    """First time a directed ray has advanced target degrees. Result in mean spins."""
    i = bisect_left(track, track[start]+target, lo=start+1)
    if i == len(track):
        return None
    goal = track[start]+target-track[i-1]
    left, right = 0., 1.
    for _ in range(28):
        t = (left+right)/2
        if advance(states[i-1][2], location(states[i-1],states[i],t)) < goal:
            left = t
        else:
            right = t
    return (i-1-start+(left+right)/2)/FRACTION

def stats(values):
    return dict(samples=len(values), low=min(values), mean=fmean(values), high=max(values))

def diagram_data():
    """2024 example. First three columns are elapsed spins, Moon bearing, next spin's solar advance."""
    es = [s for s in states("earth_sun_vectors.csv") if s[0]>=2460310.5]
    ms = [s for s in states("moon_earth_vectors.csv") if s[0]>=2460310.5]
    assert es[0][1]==ms[0][1]=="2024-Jan-01"
    track = [0.]
    for a,b in zip(es,es[1:]):
        track.append(track[-1]+advance(a[2],b[2]))
    def pos(series,t):
        i=int(t)
        return location(series[i],series[i+1],t-i)
    output=[]
    for k in range(361):
        n=after_angle(track,0,k,es) if k else 0.
        t=n*FRACTION
        e,m=pos(es,t),pos(ms,t)
        assert abs((advance(es[0][2],e)-k+180)%360-180)<1e-6
        angle=advance(e,pos(es,t+FRACTION))
        output.append([round(n,5),round(advance(es[0][2],m),3),round(angle,6)])
    return output

def check():
    earth = list(states("earth_sun_vectors.csv"))
    moon = list(states("moon_earth_vectors.csv"))
    assert len(earth)==len(moon)==9498
    assert all(e[0]==m[0]==2451544.5+i for i,(e,m) in enumerate(zip(earth,moon)))
    n = YEAR/FRACTION
    angle = 360/n
    effective = AU/n
    mean = dict(spins_per_year=n, solar_days_per_year=YEAR, degrees_per_earth_spin=angle,
                degrees_per_solar_day=360/YEAR, two_tip_degrees=2*angle,
                spins_per_two_degrees=2/angle, spins_half_orbit_mean=n/2,
                moon_orbit_in_earth_spins=MONTH/FRACTION, lunar_degrees_per_earth_spin=360*FRACTION/MONTH,
                signed_inside_roll_spins=-AU/RE, wall_contacts_per_orbit=AU/RE+1,
                orbital_degrees_per_roll_spin=360*RE/AU,
                signed_lunar_roll_spins=-LUNAR_RADIUS/RM,
                radius_for_two_degrees_km=AU/180, radius_matching_spin_magnitude_km=effective,
                effective_earth_equatorial_radii=effective/RE, excess_over_lunar_percent=100*(effective/LUNAR_RADIUS-1),
                signed_lunar_reach_roll_spins=-AU/LUNAR_RADIUS)
    track = [0.]
    increments = []
    for a,b in zip(earth,earth[1:]):
        assert dist(location(a,b,0),a[2])<1e-6 and dist(location(a,b,1),b[2])<1e-6
        da = advance(a[2],b[2])
        assert 0.9 < da < 1.1
        track.append(track[-1]+da)
        increments.append(advance(a[2],location(a,b,FRACTION)))
    half = [v for i in range(len(earth)) if (v:=after_angle(track,i,180,earth)) is not None]
    speeds, distances = [], []
    daily = []
    for i,(e,m) in enumerate(zip(earth,moon)):
        p,v = e[2], e[3]
        radial = sum(x*y for x,y in zip(p,v))/hypot(*p)
        tangent = (hypot(*v)**2-radial**2)**.5
        r = tangent*SPIN/tau
        d = hypot(*m[2])
        speeds.append(r)
        distances.append(d)
        daily.append([e[1],increments[i] if i<len(increments) else None,r,d])
    # Independent limiting cases and repeated geometry checks.
    assert abs(mean["signed_inside_roll_spins"]*mean["orbital_degrees_per_roll_spin"]+360)<1e-9
    assert abs(effective*n-AU)<1e-5
    assert abs(track[-1]/360-26)<0.01
    assert max(increments)<2
    assert min(increments)<1<max(increments)
    assert abs(fmean(increments)-angle)<0.00005
    result = dict(mean_model=mean, orbital_degrees_per_spin=stats(increments),
                  both_tips_degrees_per_spin=stats([2*v for v in increments]),
                  starts_at_least_two_combined=sum(v>=1 for v in increments),
                  spins_to_180_deg=stats(half),
                  effective_radius_km=stats(speeds), moon_distance_km=stats(distances),
                  days_within_one_percent_of_moon=sum(abs(r/d-1)<=.01 for r,d in zip(speeds,distances)),
                  radius_distance_pearson=correlation(speeds,distances))
    return result,daily

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Save summary.json in this study directory.")
    parser.add_argument("--year",type=int,help="Instead print daily rows for one year as JSON.")
    parser.add_argument("--diagram",action="store_true",help="Print 2024 orbit diagram rows as JSON.")
    args=parser.parse_args()
    if args.diagram:
        print(json.dumps(diagram_data(),separators=(",",":")))
        raise SystemExit
    result, daily=check()
    content=json.dumps(result,indent=2,allow_nan=False)+"\n"
    if args.write:
        (HERE/"summary.json").write_text(content,encoding="utf8")
    if args.year:
        print(json.dumps([row for row in daily if row[0].startswith(str(args.year))]))
    else:
        print(content,end="")
