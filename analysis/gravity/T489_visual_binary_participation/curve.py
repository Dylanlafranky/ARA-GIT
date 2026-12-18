"""T489B. Continue apparent curves from the ordered HST positions only."""
from argparse import ArgumentParser
from math import asin, copysign, radians, sin, tau
from pathlib import Path
from statistics import mean

import numpy as np
from numpy.linalg import norm
from geometry import SYSTEMS, positions, geometry, save


def cross(u, v):
    return u[..., 0]*v[..., 1] - u[..., 1]*v[..., 0]


def plane(points):
    a = np.array([radians(pa) for _, _, pa in points])
    r = np.array([rho for _, rho, _ in points])
    return np.column_stack((r*np.cos(a), r*np.sin(a)))  # north, east


def segment(triple, chord_length):
    """Signed twice-area between chord and minor arc of the circumcircle."""
    a, b, c = triple
    k = 2*cross(b-a, c-a)/(norm(b-a)*norm(c-a)*norm(c-b))
    if k == 0:
        return 0.
    t = 2*asin(np.clip(k*chord_length/2, -1., 1.))
    excess = t - sin(t) if abs(t) > 0.01 else t**3*(1/6 - t*t/120 + t**4/5040)
    return excess/(k*k)


def circle_weights(p):
    weights = []
    for i, (a, b) in enumerate(zip(p, p[1:])):
        d = norm(b-a)
        corrections = [segment(p[j:j+3], d) for j in (i-1, i) if 0 <= j <= len(p)-3]
        w = cross(a, b)
        weights.append(abs(w) + copysign(1., w)*mean(corrections))
    assert min(weights) > 0
    return weights


def fit_curve(p):
    """Map the ordered sky rays to the auxiliary circle and keep the inverse map."""
    scale = norm(p, axis=1).max()
    x, y = (p/scale).T
    mat = np.column_stack((x*x, x*y, y*y, x, y))
    coef, _, rank, _ = np.linalg.lstsq(mat, np.ones(len(mat)), rcond=None)
    assert rank == 5
    a, b, c, d, h = coef
    q = np.array([[a, b/2], [b/2, c]])
    center = np.linalg.solve(q, -.5*np.array([d, h]))
    # Transform the ellipse to a unit circle. Constant area scale cancels.
    eig, axes = np.linalg.eigh(q/(1 + center @ q @ center))
    assert min(eig) > 0 and min(np.linalg.eigvalsh(q)) > 0
    transform = (axes*np.sqrt(eig)) @ axes.T
    focus = -transform @ center  # primary's location in this circle
    assert norm(focus) < 1
    # Retain measured position angles. Take positive intersection on each ray.
    quad, lin = mat[:, :3] @ coef[:3], mat[:, 3:] @ coef[3:]
    k = 2/(np.sqrt(lin*lin + 4*quad) + lin)
    on_fit = k[:, None]*np.column_stack((x, y))
    z = (on_fit-center) @ transform
    assert np.allclose(norm(z, axis=1), 1, rtol=0, atol=1e-11)
    u, v = z[:-1], z[1:]
    turn = np.arctan2(cross(u, v), (u*v).sum(axis=1))
    assert (turn > 0).all() or (turn < 0).all()
    area = turn - cross(focus, v-u)  # twice sector area about primary
    assert (turn*area > 0).all()
    # Independent check using a triangle from A and a circular segment.
    assert np.allclose(area, cross(u-focus, v-focus)+turn-np.sin(turn), atol=1e-12, rtol=0)
    return np.abs(area)/tau, z, focus, scale*np.linalg.inv(transform)


def ellipse_weights(p):
    return fit_curve(p)[0]


def prepare(out):
    out.mkdir(exist_ok=False)
    gaps, coverage = [], []
    for system in SYSTEMS:
        points = positions(system)
        sky = plane(points)
        rows = geometry(points)
        local = circle_weights(sky)
        full = ellipse_weights(sky)
        assert 0 < sum(full) < 1
        for i, r in enumerate(rows):
            gaps.append(dict(pair=system, start=i, end=i+1, group=r["grandchild"],
                             turn_deg=r["turn_deg"], triangle=r["triangle"], mean=r["mean"],
                             two_ends=r["two_ends"], circle=local[i], ellipse=full[i]))
        for skip in [None, *range(1, len(sky)-1)]:
            f = sum(full if skip is None else ellipse_weights(np.delete(sky, skip, axis=0)))
            coverage.append(dict(pair=system, skip="none" if skip is None else skip, fraction=f))
    save(out/"curve_weights.csv", gaps)
    save(out/"coverage.csv", coverage)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("out", type=Path)
    prepare(parser.parse_args().out)

