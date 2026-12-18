"""Retrospective diagnostics on the same measured positions. No synthetic points."""
import argparse
import json
from math import radians, sqrt, copysign, hypot
from pathlib import Path
from statistics import mean, median

from geometry import HERE, SYSTEMS, boundaries, geometry, hashes, positions, read, save


def rms(values):
    return sqrt(sum(x*x for x in values))


def share_errors(system, edges):
    """First-order propagation through the two-end rule, retaining shared endpoints.

    Independence of the input rho and PA errors is an approximation.
    Work directly with the analytic derivatives, each multiplied by its input sigma.
    """
    raw = [r for r in read(HERE/"positions.csv") if r["pair"] == system]
    points = positions(system)
    gaps = geometry(points)
    weights = [r["two_ends"] for r in gaps]
    deriv = []
    for i, row in enumerate(gaps):
        h = abs(radians(row["turn_deg"]))
        g = copysign(weights[i]/h, row["turn_deg"])
        d = [0.]*(2*len(raw))
        for j, sign in [(i, -1), (i+1, 1)]:
            d[2*j] = h*points[j][1]*float(raw[j]["sigma_rho_arcsec"])
            d[2*j+1] = sign*g*radians(float(raw[j]["sigma_pa_deg"]))
        deriv.append(d)
    total = sum(weights)
    slopes = [sum(x) for x in zip(*deriv)]
    for j,(l,r) in enumerate(zip(edges,edges[1:])):
        f = sum(weights[l:r])/total
        delta = [100*(sum(col)-f*s)/total for s,col in zip(slopes,zip(*deriv[l:r]))]
        yield dict(pair=system, grandchild=j+1, share=f, approximate_sigma_pp=rms(delta))


def summed(points):
    return sum(r["two_ends"] for r in geometry(points))


def diagnostics(out):
    assert hashes(out) == json.loads((out/"freeze.json").read_text())
    dates = read(HERE/"dates.csv")
    estimates, shares, sensitivity = [], [], []
    for pair in SYSTEMS:
        t = [float(r["besselian_year"]) for r in dates if r["pair"] == pair]
        pts = positions(pair)
        edges = boundaries(len(pts)-1)
        sensitivity.extend(share_errors(pair, edges))
        # Keep the exact same four arcs. Delete alternating interior visits per arc.
        for step in (1, 2):
            weights = []
            for i,j in zip(edges, edges[1:]):
                selected = pts[i:j:step]+[pts[j]]
                weights.append(summed(selected))
            for k,(i,j) in enumerate(zip(edges, edges[1:])):
                target = (t[j]-t[i])/(t[-1]-t[0])
                frac = weights[k]/sum(weights)
                shares.append(dict(pair=pair, stride=step, grandchild=k+1, start=i,
                                   end=j, share=frac, target=target, error_pp=100*(frac-target)))
        # Local test: use the outer dates, the three positions, and no middle date.
        gaps = geometry(pts)
        for i in range(1, len(pts)-1):
            prev, after = gaps[i-1:i+1]
            days = (t[i+1]-t[i-1])*365.25
            target = (t[i]-t[i-1])*365.25
            for m in ("equal", "angle", "mean", "two_ends", "triangle"):
                f = prev[m]/(prev[m]+after[m])
                estimates.append(dict(pair=pair, middle=i, method=m, span_days=days,
                                      estimate_after_start_days=f*days, after_start_days=target,
                                      signed_error_days=f*days-target))
    for p in SYSTEMS:
        for m in ("equal","angle","mean","two_ends","triangle"):
            group = [r for r in estimates if r["pair"]==p and r["method"]==m]
            err = [abs(r["signed_error_days"]) for r in group]
            print(p, m, len(err), "middle-date median, mean, max error in days",
                  *(round(v,4) for v in [median(err),mean(err),max(err)]))
        for step in (1,2):
            e = [abs(r["error_pp"]) for r in shares if r["pair"]==p and r["stride"]==step]
            print(p, "same boundaries", step, mean(e))
    save(out/"inside_dates.csv", estimates)
    save(out/"same_boundaries.csv", shares)
    save(out/"sensitivity.csv", sensitivity)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    diagnostics(parser.parse_args().out)
