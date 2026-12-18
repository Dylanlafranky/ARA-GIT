"""T489C. Retrospective paired marks on the T489B direction diameter."""
from argparse import ArgumentParser
from pathlib import Path

import numpy as np

from curve import fit_curve, plane, cross
from geometry import HERE, positions, read, save, SYSTEMS

DAYS = 365.25
# Bond et al. 2015 Table 8, used only for scoring the inferred centre.
REFERENCE = 1968.076 + 40.840


def angles(points):
    """Signed angle from closest approach and equal-area phase, without epochs."""
    w, z, b, _ = fit_curve(points)
    e = np.linalg.norm(b)
    u = b/e
    v = np.sign(cross(z[0], z[1]))*np.array([-u[1], u[0]])
    E = np.unwrap(np.arctan2(z @ v, z @ u))
    nu = np.unwrap(np.arctan2(np.sqrt(1-e*e)*np.sin(E), np.cos(E)-e))
    M = E-e*np.sin(E)
    assert np.all(np.diff(nu) > 0) and np.allclose(np.diff(M)/(2*np.pi), w)
    return nu, M


def pair(nu, x):
    """Linear time interpolation in signed angle. Never extrapolate."""
    a = np.arccos(1-x)
    if not nu[0] <= -a < a <= nu[-1]:
        return None
    return np.array([np.interp([-a, a], nu, col) for col in np.eye(len(nu))]).T


def check(out):
    out.mkdir(exist_ok=False)
    for system in SYSTEMS:
        nu, M = angles(plane(positions(system)))
        stored = [float(r["diameter"]) for r in read(HERE/"curve_results"/"hst_phase.csv")
                  if r["pair"] == system]
        assert np.allclose(1-np.cos(nu), stored, rtol=0, atol=1e-12)
        print(system, 'signed angle at endpoints', np.degrees(nu[[0,-1]]))
        for x in (.25, .5):
            assert (pair(nu,x) is not None) == (system == "Procyon")

    sky = plane(positions("Procyon"))
    nu, M = angles(sky)
    A, B = pair(nu, .25), pair(nu, .5)
    # The two estimated midpoints should coincide under time-reflection symmetry.
    coeff = A.mean(axis=0)-B.mean(axis=0)
    active = np.flatnonzero(abs(coeff) > 1e-10)
    assert abs(coeff.sum()) < 1e-12
    dates = [r for r in read(HERE/"dates.csv") if r["pair"] == "Procyon"]
    t = np.array([float(r["besselian_year"]) for r in dates])
    assert np.all(np.diff(t)>0) and len(t)==len(nu)
    print('Days inward, outward', *((A-B) @ t * np.array([DAYS,-DAYS])))
    print('Direct zero errors in days, angle then area',
          *((np.interp(0, phase, t)-REFERENCE)*DAYS for phase in (nu,M)))
    checks = []
    for j in active:
        # Remove only the timestamp. Retain its measured sky position.
        others = active[active != j]
        anchor = t[others[0]]
        estimate = anchor - coeff[others] @ (t[others]-anchor)/coeff[j]
        # Same four dates, fitting elapsed time against the unwrapped area phase.
        rate, offset = np.polyfit(M[others], t[others]-anchor, 1)
        area_est = anchor + offset + rate*M[j]
        checks.append(dict(index=j, date=dates[j]["date_ut"], coefficient=coeff[j],
                           pair_days=(estimate-t[j])*DAYS, area_days=(area_est-t[j])*DAYS))
    save(out/"date_checks.csv", checks)
    for key in ("pair_days", "area_days"):
        print(key, 'mean absolute error', np.mean([abs(r[key]) for r in checks]))

    rows = []
    for skip in [None, *range(1,len(t)-1)]:
        ids = np.arange(len(t)) if skip is None else np.delete(np.arange(len(t)),skip)
        phase, _ = angles(sky[ids])
        for x in (.25, .50, .75, 1.):
            weights = pair(phase,x)
            assert weights is not None
            left, right = weights @ t[ids]
            centre = (left+right)/2
            rows.append(dict(skip="none" if skip is None else skip, diameter=x, inward=left,
                             outward=right, centre=centre, offset_days=(centre-REFERENCE)*DAYS))
    save(out/"paired_crossings.csv", rows)
    for r in rows[:4]:
        print(r["diameter"], "full estimate, difference and omission range in days",
              r["centre"],r["offset_days"],np.percentile(
                  [a["offset_days"] for a in rows[4:] if a["diameter"]==r["diameter"]], [0,100]))


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("out",type=Path)
    check(parser.parse_args().out)
