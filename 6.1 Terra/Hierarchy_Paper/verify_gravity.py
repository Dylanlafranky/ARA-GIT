"""Reconstruct the Mars figure and audit the notebook's G1 comparisons.

Read-only. Python 3.10+, standard library. The archived data are fitted trajectories.
This checks a calculation independently, using the same inputs, not new observations.
"""
import csv
import gzip
from collections import Counter
from datetime import timedelta
from math import hypot, sqrt
from pathlib import Path
from statistics import median

from mars_replay import DT, START, close, recover, require

ROOT = Path(__file__).resolve().parents[2] / "analysis/gravity/connection_scale_G1_2026-12-17"
RESULTS = ROOT / "results"


def rows(name):
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def maven():
    source = ROOT/"data/maven/Mars.csv.gz"
    with gzip.open(source, "rt", encoding="ascii", newline="") as f:
        raw = list(csv.DictReader(f))
    require(len(raw)==17281,"MAVEN trajectory length")
    for i,row in enumerate(raw):
        close(float(row["jd_tdb"]),2457540.5+i*DT/86400,2e-9)
    v = [tuple(1000*float(row["v"+axis+"_km_s"]) for axis in "xyz") for row in raw]
    estimates = recover(v)
    stored = rows("maven_estimates.csv")
    scores = rows("maven.csv")
    indices = list(estimates)
    require(indices==[int(z["sample"]) for z in stored]==[int(z["sample"]) for z in scores],
            "Different crossings in the reconstruction, estimates or scores")
    require(len(indices)==22 and all("range_km" not in r for r in stored),"MAVEN inputs")
    pairs = []
    for i, original, scored in zip(indices,stored,scores):
        side, radius, fixed, exponent = estimates[i]
        require(original.items() <= scored.items(), "Estimate changed during scoring")
        require(side == scored["branch"] and scored["tdb"]==(START+timedelta(seconds=DT*i)).isoformat(),
                "MAVEN branch/time")
        close(radius,float(scored["S_km"]),2e-7)
        close(exponent,float(scored["p"]),1e-8)
        # Analytical derivative versus a 0.01 s numerical derivative.
        close(fixed,float(scored["corrected_km"]),2e-6)
        close(float(scored["corrected_km"]),float(scored["S_km"])/(1+float(scored["predicted_bias_pct"])/100))
        truth = hypot(*(float(raw[i][axis+"_km"]) for axis in "xyz"))
        close(truth,float(scored["range_km"]))
        a, b = radius-truth, fixed-truth
        close(100*abs(a)/truth,float(scored["before_pct"]),1e-8)
        close(100*abs(b)/truth,float(scored["after_pct"]),1e-7)
        require(abs(b)<abs(a) and ((a<0)==(side=="rising pull")), "MAVEN signs or improvement")
        pairs.append((side,a,b))
    stats = []
    for side,expected in [("rising pull",(-11.67,11.67,.76)),("falling pull",(13.49,13.49,.78)),
                          ("all",(.52,12.74,.77))]:
        values = [(a,b) for name,a,b in pairs if side=="all" or side==name]
        old, new = zip(*values)
        observed = tuple(round(x,2) for x in (median(old),median(map(abs,old)),median(map(abs,new))))
        require(observed==expected and len(values)==(22 if side=="all" else 11),"MAVEN medians")
        stats.append((side,len(values),*observed))
    return stats


def gravity():
    """Other G1 checks are scored from the retained pass records."""
    june = [r for r in rows("orbits.csv") if r["stencil"]=="5"]
    july = [r for r in rows("turn.csv") if r["step_s"]=="10"]
    expected = Counter(Mercury=6,Mars=7)
    for passes in (june,july):
        require(Counter(r["body"] for r in passes)==expected,"Missing G1 passes")
    for record in june:
        g0,g1,d,h = (float(record[k]) for k in ("g0","g1","d_km","h_km"))
        x = 2*g1/(g0+g1)
        close(x,float(record["x_high"]))
        s = d/(sqrt((2-x)/x)-1)
        close(s,float(record["S_km"]))
        close(s,d/(sqrt(g0/g1)-1))
        prediction = g0/(1+h/s)**2
        close(prediction,float(record["sphere_prediction"]))
        close(100*abs(prediction/float(record["g2"])-1),float(record["sphere_error_pct"]))
    for record in july:
        reference = float(record["g_future"])
        for name in ("estimated","sphere","circle"):
            value = float(record[name+"_prediction"])
            close(100*abs(value/reference-1),float(record[name+"_error_pct"]))
        require(float(record["sphere_error_pct"])<float(record["estimated_error_pct"]),
                "Fixed-square and fitted exponent ranking changed")
    for name, target in (("Mercury",(.0098, 2.00016,.0085,.0024)),("Mars",(.0691,2.00538,.1332,.0224))):
        def middle(data,key,n=4):
            return round(median(float(r[key]) for r in data if r["body"]==name),n)
        require((middle(june,"sphere_error_pct"),middle(july,"p",5),
                 middle(july,"estimated_error_pct"),middle(july,"sphere_error_pct"))==target,"G1 medians")
    heights=rows("earth.csv")
    require(len(heights)==8,"Earth comparisons")
    for r in heights:
        delta=abs(float(r["sphere_drop_uGal"])-float(r["circle_drop_uGal"]))
        close(delta,float(r["separation_uGal"]))
        require(delta<.0000124 and float(r["allowance_uGal"])>4.93,"G1 Earth resolution")
    return maven()


if __name__=="__main__":
    print("G1 | crosses | initial signed median | initial & corrected absolute medians in km")
    for branch, n, signed, before, after in gravity():
        print(f"{branch:13} {n:2} {signed:+6.2f} {before:6.2f} {after:6.2f}")
    print("26 orbital pass comparisons, eight ground checks and the 22 MAVEN crossings verified.")

