"""Exploratory T489B check of a different part of each orbit using earlier observations."""
from argparse import ArgumentParser
from math import cos, sin, tau
from pathlib import Path
from statistics import mean, median

import numpy as np
from curve import cross, fit_curve, plane
from curve_score import phase
from geometry import HERE, SYSTEMS, positions, read, save


def check(out):
    rows, overview, angles = [], [], []
    for system in SYSTEMS:
        def get(system_file):
            return [r for r in read(HERE/system_file) if r["pair"] == system]

        # Only the ordered HST positions determine the shape and the phase.
        p = plane(positions(system))
        w, z, focus, inverse = fit_curve(p)
        e = np.linalg.norm(focus)
        assert 0 < e < 1
        sign = np.sign(cross(z[0], z[1]))
        along = focus/e
        across = sign*np.array([-along[1], along[0]])
        E = np.unwrap(np.arctan2(z @ across, z @ along))
        nu = np.unwrap(np.arctan2(np.sqrt(1-e*e)*np.sin(E), np.cos(E)-e))
        assert np.all(np.diff(nu) > 0)
        M = E-e*np.sin(E)
        assert np.allclose(np.diff(M)/tau, w, rtol=0, atol=1e-12)
        for i, a in enumerate(nu):
            angles.append(dict(pair=system, index=i, eccentricity=e, true_deg=np.degrees(a)%360,
                               diameter=1-cos(a), major_axis_diameter=1-cos(E[i]),
                               turn_since_start=np.degrees(a-nu[0])))
        # Calibrate one clock with only the two HST endpoint epochs. No published period.
        dates = get("dates.csv")
        t0, t1 = (float(dates[i]["besselian_year"]) for i in (0, -1))
        period = (t1-t0)/sum(w)
        epoch = t0-period*M[0]/tau

        def apparent(y):
            _, angle = phase(y, period, e, epoch)
            return inverse @ (along*cos(angle) + across*sin(angle) - focus)

        for y, obs in ((t0, p[0]), (t1, p[-1])):
            model = apparent(y)
            assert abs(cross(model, obs)) < 1e-10 and model @ obs > 0
        for r in get("historical_radii.csv"):
            t = float(r["besselian_year"])
            assert t < t0
            obs = float(r["rho_arcsec"])
            est = np.linalg.norm(apparent(t))
            rows.append(dict(**r, estimate_arcsec=est, error_arcsec=est-obs,
                             abs_relative_pct=100*abs(est-obs)/obs))
        historic = [r for r in rows if r["pair"] == system]
        groups = ["all"] if system=="Sirius" else ["all","retained_by_authors","excluded_by_authors"]
        for group in groups:
            batch = [r for r in historic if group=="all" or r["source_group"]==group]
            assert len(batch) == {("Sirius","all"):66, ("Procyon","all"):55,
                                  ("Procyon","retained_by_authors"):39,
                                  ("Procyon","excluded_by_authors"):16}[system,group]
            errors = [r["error_arcsec"] for r in batch]
            overview.append(dict(pair=system, group=group, n=len(batch), period=period,
                                 start_deg=np.degrees(nu[0])%360, end_deg=np.degrees(nu[-1])%360,
                                 turn_deg=np.degrees(nu[-1]-nu[0]), bias_arcsec=mean(errors),
                                 mae_arcsec=mean(map(abs,errors)), median_abs_arcsec=median(map(abs,errors)),
                                 mean_abs_relative_pct=mean(r["abs_relative_pct"] for r in batch)))
            print(overview[-1])
    save(out/"hst_phase.csv", angles)
    save(out/"historical_check.csv", rows)
    save(out/"historical_summary.csv", overview)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("out", type=Path)
    check(parser.parse_args().out)

