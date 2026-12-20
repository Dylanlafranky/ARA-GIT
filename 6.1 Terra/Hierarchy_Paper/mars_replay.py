"""Reproduce Figure 10 with Python 3.10+ and the included velocity file.

python -B mars_replay.py           # estimate using only velocities, times and the field model
python -B mars_replay.py --score   # also open the separate file of trajectory ranges

No third-party packages, network requests or changes to the files. These are reconstructed
NASA/JPL Horizons states, not independent in-flight distance measurements. See SOURCES.txt.
"""
import argparse
import csv
from datetime import datetime, timedelta
import gzip
from math import cos, fsum, hypot, isclose, radians, sin
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
START = datetime(2016, 6, 1)
DT = 10


def require(condition, message):
    if not condition:
        raise ValueError(message)


def close(x, y, tol=1e-9):
    require(isclose(x, y, abs_tol=tol, rel_tol=0), f"G1 mismatch: {x} vs {y}")


def dot(a, b):
    return fsum(x*y for x, y in zip(a,b))


def difference(a, b, multiplier):
    return tuple(x - multiplier*y for x,y in zip(a,b))


def estimate(v, a, j):
    """Instantaneous central approximation. Inputs are in SI units."""
    g = hypot(*a)
    n = tuple(-x/g for x in a)
    vr = dot(v,n)
    tangent = difference(v,n,vr)
    require(hypot(*tangent)>=1 and abs(vr)>=1, "Degenerate trajectory")
    c = -dot(j,tangent)/dot(tangent,tangent)
    require(c>0, "No restoring component")
    return g/c, n, dot(j,n)/(vr*c)


def correct(radius, n, v, date):
    """Check the archived one-step shape correction with an analytic derivative.

    With n radial, z the pole, u = n.z, m = GM/r² and E proportional to 1/r²,
    acceleration = m (-n + E q), q = (5u² - 1)n - 2u z. Hold the pole fixed
    for this local derivative, as in the notebook. The constant m cancels from
    the recovery. Its fractional derivative and that of E are both -2 vr/r.
    """
    t = (date-2451545.0)/36525
    ra, dec = radians(317.68143-.1061*t), radians(52.88650-.0609*t)
    pole = (cos(dec)*cos(ra), cos(dec)*sin(ra), sin(dec))
    vr = dot(v,n)
    w = vr/radius
    dn = tuple(x/radius for x in difference(v,n,vr))
    u, du = dot(n,pole), dot(dn,pole)
    e = 1.5 * .0019566 * (3396000.0/radius)**2
    q = tuple((5*u*u-1)*x-2*u*z for x,z in zip(n,pole))
    dq = tuple((5*u*u-1)*dx + 10*u*du*x - 2*du*z for x,dx,z in zip(n,dn,pole))
    a = tuple(-x+e*y for x,y in zip(n,q))
    j = tuple(2*w*x-dx+e*(dy-4*w*y) for x,dx,y,dy in zip(n,dn,q,dq))
    shifted, _, _ = estimate(v,a,j)
    return radius**2/shifted


def recover(velocities):
    """Locate the declared threshold crossings using velocity columns alone."""
    found = {}
    previous = None
    for i in range(2, len(velocities)-2):
        window = velocities[i-2:i+3]
        a = tuple((a-8*b+8*d-e)/(12*DT) for a,b,_,d,e in zip(*window))
        rising = hypot(*a)>=2.5
        if previous is not None and previous != rising:
            j = tuple(fsum((-a,16*b,-30*c,16*d,-e))/(12*DT**2)
                      for a,b,c,d,e in zip(*window))
            v = window[2]
            radius, n, p = estimate(v,a,j)
            corrected = correct(radius,n,v,2457540.5+i*DT/86400)
            found[i] = ("rising pull" if rising else "falling pull",radius/1000,corrected/1000,p)
        previous = rising
    return found


def load_velocities(path):
    with gzip.open(path,"rt",encoding="ascii",newline="") as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames==["jd_tdb","vx_km_s","vy_km_s","vz_km_s"], "Expected velocity file")
        vectors = []
        for i,row in enumerate(reader):
            close(float(row["jd_tdb"]),2457540.5+i*DT/86400,2e-9)
            vectors.append(tuple(1000*float(row["v"+axis+"_km_s"]) for axis in "xyz"))
    require(len(vectors)==17281,"Complete two-day trajectory expected")
    return vectors


def score(estimates, references):
    """Reserve the magnitude of position for the error calculation."""
    with references.open(encoding="ascii",newline="") as f:
        records = list(csv.DictReader(f))
    require([int(r["sample"]) for r in records] == list(estimates),"Crossing list differs")
    errors=[]
    for r in records:
        side, radius, fixed, _ = estimates[int(r["sample"])]
        reference=float(r["reference_distance_km"])
        errors.append((side,radius-reference,fixed-reference))
    print("\nDistance error in km. Negative means too near the centre.")
    print("Passage         Count   Signed median   Median absolute error    Improved")
    print("                         without J2       before        after")
    for branch in ("rising pull","falling pull","all"):
        vals = [(a,b) for side,a,b in errors if branch=="all" or branch==side]
        a,b = zip(*vals)
        wins = sum(abs(y)<abs(x) for x,y in vals)
        print(f"{branch:14} {len(vals):5} {median(a):15.2f}"
              f" {median(map(abs,a)):13.2f} {median(map(abs,b)):12.2f} {wins:9}")


def main():
    parser=argparse.ArgumentParser(description="Replay the two passes through the same pull.")
    parser.add_argument("--score",action="store_true",help="compare to the separate reference distances")
    args=parser.parse_args()
    estimates=recover(load_velocities(HERE/"velocities.csv.gz"))
    print("MAVEN distance estimates in km from velocities and the specified Mars model")
    print("TDB                     Passage          Sphere      With J2")
    for i,(branch,before,after,_) in estimates.items():
        stamp=(START+timedelta(seconds=i*DT)).isoformat()
        print(f"{stamp}     {branch:13} {before:10.3f}  {after:10.3f}")
    if args.score:
        score(estimates,HERE/"reference.csv")
    else:
        print("\nReference distances were left unopened. Add --score to check the estimates.")


if __name__=="__main__":
    main()
