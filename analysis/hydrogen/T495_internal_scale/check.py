"""Reproduce T495 with Python 3.10+ and the standard library. No network."""
import csv
import json
from functools import cache
from fractions import Fraction as F
from math import comb, exp, factorial, fsum, isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
A0_NM = 0.0529177210544  # fixed-centre convention, as in the July file
EV_PER_CM = 100 * 6.62607015e-34 * 299792458 / 1.602176634e-19
LETTERS = "spdfghiklmno"


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def key(label):
    return int(label[:-1]), LETTERS.index(label[-1])


def label(n, l):
    return f"{n}{LETTERS[l]}" if l < len(LETTERS) else f"{n}(l={l})"


def square(p):
    # Polynomial coefficients in ascending powers.
    out = [0] * (2 * len(p) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(p):
                out[i+j] += a*b
    return out


def integral(p, k):
    # Exact integral of exp(-t) t^k p(t) from 0 to infinity.
    return sum(c * factorial(i+k) for i, c in enumerate(p) if c)


def polynomial(n, l):
    # R is proportional to exp(-t/2) P(t), t = 2r/n in atomic units.
    # Multiply P by (n-l-1)! for integer coefficients. Normalize afterwards.
    assert 0 <= l < n
    m = n-l-1
    p = [0]*l + [(-1)**k * comb(n+l, m-k) * (factorial(m)//factorial(k))
                 for k in range(m+1)]
    return p


@cache
def radial(n, l):
    p = polynomial(n,l)
    q = square(p)
    norm = integral(q, 2)
    scale = F(n, 2)
    S = scale * F(integral(q, 3), norm)
    V = -F(integral(q, 1), norm) / scale
    # Gradient norm including the angular term, in Hartree.
    twice_deriv = [2*(i+1)*a-b for i, (a, b) in enumerate(zip(p[1:]+[0], p))]
    grad = F(integral(square(twice_deriv), 2), 4) + l*(l+1)*integral(q, 0)
    K = grad / (2*norm*scale**2)
    assert S == F(3*n*n-l*(l+1), 2)
    assert -V == 2*K == F(1, n*n)
    assert K+V == -F(1, 2*n*n)
    return S, -1/V, K, V


def states():
    rows = []
    params = [(n, l) for n in range(1, 13) for l in range(n)]
    params += [(n, l) for n in [50, 100] for l in (0, n-1)]
    for n, l in params:
        S, H, K, V = radial(n, l)
        rows.append(dict(orbital=label(n,l), n=n, ell=l, mean_a0=float(S),
                         mean_nm=float(S)*A0_NM, harmonic_a0=float(H),
                         kinetic_Hartree=float(K), potential_Hartree=float(V),
                         binding_rel_1s=float(-2*(K+V)),
                         virial_x=float(4*K/(-V+2*K)), rms_speed_rel_1s=float(2*K)**0.5,
                         mean_ratio=float(S/F(3,2)), harmonic_ratio=float(H)))
    write("states.csv", rows)
    print(len(rows), "model orbitals, exact moment and virial checks passed")
    pairs = []
    for n in range(1, 12):
        for l in range(n):
            for j in range(n+1):
                r = radial(n+1,j)[0]/radial(n,l)[0]
                pairs.append(dict(n_from=n, start=label(n,l), end=label(n+1,j),
                                  orbital_dipole=int(abs(l-j)==1), mean_ratio=float(r),
                                  expands=int(r>1), binding_ratio=(n/(n+1))**2))
    write("shell_pairs.csv", pairs)
    for last in [5, 12]:
        subset = [p for p in pairs if p['n_from'] < last]
        dipole = [p for p in subset if p['orbital_dipole']]
        for group in [subset, dipole]:
            print("through n", last, "expansions", sum(p['expands'] for p in group),
                  "/", len(group), "equal", sum(p['mean_ratio']==1 for p in group))
    print("First non-growth", next(p for p in pairs if not p['expands']))


def levels():
    data = read("levels.csv")
    limit = float(data.pop()["level_cm_inv"])
    assert len(data)==25 and len({(d['orbital'],d['j']) for d in data})==25
    assert {key(d["orbital"]) for d in data} == {(n,l) for n in range(1,6) for l in range(n)}
    out = []
    for row in data:
        E = float(row["level_cm_inv"])
        B = limit-E
        S,H,_,_ = radial(*key(row["orbital"]))
        c = B/limit
        out.append(dict(**row, supplied_eV=E*EV_PER_CM, remaining_eV=B*EV_PER_CM,
                        binding_rel_1s=c, progress_x=2*E/limit, mean_a0=float(S),
                        harmonic_a0=float(H), mean_error_pct=100*(1.5/float(S)/c-1),
                        harmonic_error_pct=100*(1/float(H)/c-1)))
    write("level_check.csv",out)
    # The reference is excluded from scoring.
    for col in ["mean_error_pct","harmonic_error_pct"]:
        errors = [abs(x[col]) for x in out if x["orbital"]!="1s"]
        print(col, "within 1%", sum(e<1 for e in errors), "/",len(errors), "worst %",max(errors))
    for n in range(1,5):
        groups = [[r["remaining_eV"] for r in out if key(r["orbital"])[0]==k] for k in (n,n+1)]
        assert min(groups[0])>max(groups[1])


def spectra():
    data = read("frequency_inputs.csv")
    ref = data.pop(0)
    assert ref["id"] == "A7"
    out = []
    def diff(row, idx):
        return (1/radial(*key(row["initial"]))[idx] - 1/radial(*key(row["final"]))[idx])
    for row in data:
        measured = float(row["kHz"])
        result = dict(row)
        for idx, metric in enumerate(("mean","harmonic")):
            estimate = float(ref["kHz"])*float(diff(row,idx)/diff(ref,idx))
            result[metric+"_kHz"] = estimate
            result[metric+"_delta_kHz"] = estimate-measured
            result[metric+"_ppm"] = 1e6*(estimate-measured)/measured
        out.append(result)
        print(row["id"], "mean vs harmonic errors (ppm)",
              round(result["mean_ppm"],3), round(result["harmonic_ppm"],3))
    write("frequency_check.csv",out)


def survival(name, r):
    # Exact radial tail integrals for low states, r in a0.
    if name == "1s":
        return exp(-2*r)*(1+2*r+2*r*r)
    if name == "2s":
        return exp(-r)*(1+r+r*r/2+r**4/8)
    if name == "2p":
        return exp(-r)*fsum(r**k/factorial(k) for k in range(5))
    raise ValueError(name)


def radius(name, fraction):
    lo, hi = 0., 100.
    for _ in range(80):
        mid = (lo+hi)/2
        if survival(name,mid)>1-fraction:
            lo=mid
        else:
            hi=mid
    assert isclose(1-survival(name,hi),fraction,abs_tol=1e-12)
    return hi


def shapes():
    rows = []
    for name in ("1s","2s","2p"):
        row = dict(orbital=name, inside_1a0=1-survival(name,1), beyond_6a0=survival(name,6))
        for q in (10,50,90):
            r = radius(name,q/100)
            row[f"r{q}_a0"] = r
            row[f"r{q}_rel_1s"] = r/radius("1s",q/100)
        print(row)
        rows.append(row)
    write("radial_shape.csv",rows)


def driven():
    path = ROOT/"Mapping"/"quantum_fluorescence_ara_result.json"
    data = json.loads(path.read_text(encoding="utf-8"))["H_Lyman_alpha"]["regimes"]
    out = []
    for name, record in data.items():
        trace = record["trajectory_sample"]
        points = []
        for t,p in zip(trace["times_s"],trace["rho_ee"],strict=True):
            assert 0<=p<=1
            s = (1-p)*1.5+p*5
            c = (1-p)+p/4
            points.append(dict(regime=name, time_ns=t*1e9, excited=p, population_x=2*p,
                               mean_a0=s, mean_rel_1s=s/1.5, harmonic_rel_1s=1/c,
                               mean_binding_rel_1s=c, progress_x=2*(1-c)))
        out.extend(points)
        turns = [b for a,b,c in zip(points,points[1:],points[2:])
                 if (b['excited']-a['excited'])*(c['excited']-b['excited'])<0]
        print(name, len(points), "max supplied sample p", max(p["excited"] for p in points),
              "first extrema", [(p["time_ns"],p["population_x"],p["mean_rel_1s"]) for p in turns[:2]])
    assert len(data)==4 and len(out)==2000
    write("driven.csv",out)


if __name__ == "__main__":
    states()
    levels()
    spectra()
    shapes()
    driven()
