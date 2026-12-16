"""T478 second numerical route, pure Python. No imports from prediction or RK4 code."""
import argparse
from collections import defaultdict
import csv
import gzip
from hashlib import sha256
from math import atan2, cos, hypot, pi, sin, sqrt, acos
from pathlib import Path
import json


def rows(p):
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def params(s):
    return (float(s[k]) for k in ("mass_kg", "omega_rad_s", "L_m", "k_N_m", "A_m"))


def oracle(s, target):
    """Exact passage time from positive peak to |d|, segment by segment."""
    m, om, L, k, A = params(s)
    fixed = s["kind"] == "fixed"
    breaks = [0.] if fixed else [j*L/4 for j in range(4) if A>j*L/4]
    potential = k/2*sum((A-b)**2 for b in breaks)
    # Start from rest in the relative coordinate. In each region solve the
    # constant-coefficient equation by rotating about its own equilibrium.
    x, v, elapsed = A, 0., 0.
    for i in range(len(breaks)-1, -1, -1):
        nu = sqrt(om**2 + 2*k*(i+1)/m)
        shift = (2*k/m)*sum(breaks[:i+1])/nu**2
        r = hypot(x-shift,v/nu)
        phase0 = atan2(-v/nu, x-shift)
        end = max(target, breaks[i])
        phase1 = acos(min(1.,max(-1.,(end-shift)/r)))
        elapsed += (phase1-phase0)/nu
        x = end
        v = -nu*r*sin(phase1)
        if end == target:
            return elapsed, v, potential
    raise ValueError("Missing segment")


def audit(out):
    check = defaultdict(float)
    def add(key, x):
        if not abs(x) < float("inf"):
            raise ValueError(key)
        check[key] = max(abs(x), check[key])
    turns, work = rows(out/"turn_scores.csv"), rows(out/"work_scores.csv")
    for name, table in (("turn", turns),("work",work)):
        originals = rows(out/f"{name}_forecasts.csv")
        assert all(all(s[k]==v for k,v in o.items()) for s,o in zip(table,originals,strict=True))
    assert len(turns)==3888 and len(work)==648
    for t in turns:
        d = float(t["q2_m"])-float(t["q1_m"])
        loading = d*(float(t["v2_m_s"])-float(t["v1_m_s"]))>0
        time_to_d, _, _ = oracle(t,abs(d))
        half, _, u = oracle(t,0)
        m, om, L, k, A = params(t)
        H = 2*half
        grid = [0] if t["kind"]=="fixed" else [0,.25,.5,.75]
        fraction = k*sum(max(0.,abs(d)-a*L)**2 for a in grid)/u
        add("initial cut",fraction-float(t["x"]))
        add("calibration H",float(t["H_s"])/H-1)
        assert t["event"]==("peak" if loading else "empty")
        first = time_to_d if loading else half-time_to_d
        add("turn time over H",(first-float(t["turn_s"]))/H)
        peak = first if loading else first+half
        add("next peak over H",(peak-float(t["next_peak_s"]))/H)
        add("reported timing error",abs(first-float(t["predicted_turn_s"]))/H-float(t["error_H"]))
    for s in work:
        m, om, L, k, A = params(s)
        t, w, U = oracle(s,0.)
        w *= int(s["sign"])
        V = float(s["v1_m_s"])
        for arm, sign in (("left",-1),("right",1)):
            q = V*sin(om*t)/om
            vel = V*cos(om*t)+sign*w/2
            gain = .5*m*(vel*vel - V**2 + om**2*(q*q - A*A/4))
            add(arm+" work over U",(gain-float(s[arm+"_J"]))/U)
            if sign==1:
                add("reported work error",abs(gain-float(s["moving_right_J"]))/U-float(s["err_moving_U"]))
        add("timing ratio",float(s["duration_ratio"])-1.)
        expected = 4 if s["kind"]=="fixed" else 1
        if s["kind"]=="slack":
            expected = sum(A>b*L for b in (0,.25,.5,.75))
        assert int(s["peak_count"])==expected
        n = expected-1 if s["kind"]=="slack" else 0
        assert int(s["switches_on"])==int(s["switches_off"])==n
    # Direct inspection file for the two directions, zero shared motion and matched exterior.
    nrows = 0
    examples = set("R028 R029 R030 R244 R245 R246 R460 R461 R462".split())
    seen = defaultdict(int)
    with gzip.open(out/"release_history.csv.gz","rt",encoding="utf-8") as src, \
         (out/"example_paths.csv").open("w",encoding="utf-8",newline="") as f:
        reader = csv.DictReader(src)
        writer = csv.DictWriter(f,reader.fieldnames,lineterminator="\n")
        writer.writeheader()
        for r in reader:
            nrows += 1
            if r["id"] in examples:
                writer.writerow(r)
                seen[r["id"]]+=1
            add("trace TE sum",sum(float(r[k]) for k in ("TE1","TE_link","TE2"))-2)
    assert nrows==125064 and set(seen)==examples and all(x==193 for x in seen.values())
    results = dict(method="piecewise harmonic rotation",turns=len(turns),releases=len(work),
                   history_rows=nrows, worst_discrepancies=dict(check),
                   within_1e_6=all(v<1e-6 for v in check.values()))
    (out/"audit.json").write_text(json.dumps(results,indent=2)+"\n",encoding="utf8")
    print(json.dumps(results,indent=2))
    if not results["within_1e_6"]:
        raise RuntimeError("Independent arithmetic discrepancy")
    files = sorted(p for p in out.iterdir() if p.is_file() and p.name!="SHA256SUMS.txt")
    (out/"SHA256SUMS.txt").write_text("".join(f"{sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
                                              for p in files),encoding="utf8")


if __name__=="__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("out",type=Path)
    audit(cmd.parse_args().out)
