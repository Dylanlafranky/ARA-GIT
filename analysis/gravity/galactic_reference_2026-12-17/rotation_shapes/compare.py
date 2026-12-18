"""Offline exploration of near-doublings. See PLAN.md. Python 3.10+."""
import csv
import hashlib
from io import BytesIO
from math import isclose, log, sqrt
from pathlib import Path
from statistics import median, quantiles
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "Mapping"))
from galactic_rotation_phi_test import ROTATION_CURVE


def checked(name, digest):
    raw = (HERE / name).read_bytes()
    if name.endswith(".mrt"):
        raw = raw.replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == digest
    return raw


def catalogue():
    meta = checked("SPARC_Lelli2016c.mrt",
                   "5aa0501f6b0d881fa579030e315e7b5b6ef561a5bd3a07472f9929c7e5728243")
    archive = checked("Rotmod_LTG.zip",
                      "0a80cc90714828cc28b7dd57923576714d209f2490328c087c4a4ad607faf588")
    rows = [row.split() for row in meta.decode("latin1").splitlines()[-175:]]
    assert all(len(row) == 19 for row in rows)
    curves = {}
    with ZipFile(BytesIO(archive)) as z:
        assert len(z.namelist()) == len({row[0] for row in rows}) == 175
        for row in rows:
            name, inc, quality = row[0], float(row[5]), int(row[17])
            raw = z.read(name + "_rotmod.dat").splitlines()
            if inc < 30 or quality not in (1, 2):
                continue
            pts = [tuple(map(float, line.split()[:3])) for line in raw
                   if line.strip() and not line.startswith(b"#")]
            assert all(a[0] < b[0] for a, b in zip(pts, pts[1:]))
            curves[name] = [(r, v, err) for r, v, err in pts
                            if r > 0 and v > 0 and 0 <= err*10 <= v + 1e-10]
    assert len(curves) == 153
    return curves


def step(name, a, b):
    r, v, dv = a
    R, V, dV = b
    q, w = R/r, V/v
    c = (w/q)**2
    assert isclose(c/q, (V**2/R**3)/(v**2/r**3))
    return dict(galaxy=name, r1_kpc=r, r2_kpc=R, v1_kms=v, v2_kms=V,
                err1_kms=dv, err2_kms=dV, radius=q, speed=w, connection=c,
                quotient=c/q, flat_error=abs(log(w)),
                point_error=abs(log(w*sqrt(q))), solid_error=abs(log(w/q)))


def pairs(curves, tolerance):
    outer, inner = {}, {}
    for name, pts in curves.items():
        if len(pts) < 2:
            continue
        end = pts[-1]
        # In exact ties use the smaller radius. Radii are in ascending order.
        mid, start = [min(pts, key=lambda p: round(abs(p[0]-end[0]/k), 10))
                      for k in (2, 4)]
        for dst, a, b in ((outer, mid, end), (inner, start, mid)):
            if abs(b[0]/a[0]-2) <= tolerance+1e-10:
                dst[name] = step(name, a, b)
    common = sorted(inner.keys() & outer.keys())
    return list(outer.values()), [inner[g] for g in common], [outer[g] for g in common]


def similar_span(curves, target, tolerance):
    """Additional comparison chosen after the doubling analysis."""
    rows = []
    for name, pts in curves.items():
        if len(pts) < 2:
            continue
        end = pts[-1]
        start = min(pts, key=lambda p: round(abs(p[0]-end[0]/target), 10))
        pair = step(name, start, end)
        if abs(pair["radius"]/target-1) <= tolerance:
            rows.append(pair)
    return rows


def report(title, rows):
    print(title, len(rows))
    for key in ("radius", "speed", "connection", "quotient", "v2_kms"):
        vals = [x[key] for x in rows]
        print(key, "Q1 median Q3", *(round(i, 5) for i in quantiles(vals, method="inclusive")))
    print("Within 10% of own speed / 236", sum(abs(x["speed"]-1) <= .1+1e-10 for x in rows),
          sum(abs(x["v2_kms"]/236-1) <= .1+1e-10 for x in rows))
    keys = ("flat_error", "point_error", "solid_error")
    print("Median absolute log errors, flat / point / solid",
          *(round(median(x[k] for x in rows), 5) for k in keys))
    print("Smallest error counts", *(sum(x[k] == min(x[j] for j in keys) for x in rows)
                                     for k in keys))


def save(name, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    data = [(row["R_kpc"], row["Vc_km_s"], row["sigma_Vc_km_s"]) for row in ROTATION_CURVE]
    mw = [step("Milky Way", data[0], pt) for pt in data]
    save("milky_way.csv", mw)
    last = mw[-1]
    print("Milky Way, inner / outer", 1/last["quotient"],
          "fixed speed", last["radius"]**3, "remaining factor", 1/last["speed"]**2)
    curves = catalogue()
    print("Galaxies after Q and inclination cuts", len(curves),
          "with eligible points", sum(bool(p) for p in curves.values()),
          "retained points", sum(map(len, curves.values())))
    for tol in (.2, .4):
        out, tin, tout = pairs(curves, tol)
        print("Radius range", 2-tol, 2+tol)
        report("All outer", out)
        report("Paired inner", tin)
        report("Paired outer", tout)
        delta = [a["flat_error"] - b["flat_error"] for a, b in zip(tin, tout)]
        print("Closer to constant speed on outer step / tied",
              sum(d > 0 for d in delta), delta.count(0))
        if tol == .2:
            save("outer.csv", out)
            save("paired_inner.csv", tin)
    for tol in (.10, .05):
        span = similar_span(curves, last["radius"], tol)
        factors = [1/x["quotient"] for x in span]
        print("Additional span comparison", tol, len(span), "Q1 median Q3",
              quantiles(factors, method="inclusive"),
              "within 10% of MW", sum(abs(f*last["quotient"]-1) <= .10 for f in factors))
        if tol == .10:
            save("similar_span.csv", span)


if __name__ == "__main__":
    main()
