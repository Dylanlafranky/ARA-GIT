"""T489B. Only this stage uses epochs and published relative orbit elements."""
from argparse import ArgumentParser
from math import acos, atan2, cos, degrees, sin, sqrt, tau
from pathlib import Path
from statistics import mean

from geometry import HERE, SYSTEMS, read, save, boundaries

# Bond et al. 2017, Table 4 and 2015, Table 8. P in years, e, T0 in years.
ELEMENTS = {"Sirius": (50.1284, .59142, 1994.5715), "Procyon": (40.840, .39785, 1968.076)}


def phase(y, period, e, epoch):
    m = tau*(y-epoch)/period
    E = m
    for _ in range(12):
        E -= (E-e*sin(E)-m)/(1-e*cos(E))
    assert abs(E-e*sin(E)-m) < 1e-12
    f = atan2(sqrt(1-e*e)*sin(E), cos(E)-e) + tau*round(E/tau)
    assert abs(cos(f)-(cos(E)-e)/(1-e*cos(E))) < 1e-12
    return f, E


def crossing(f, period, e, epoch):
    E = atan2(sqrt(1-e*e)*sin(f), e+cos(f))
    E += tau*round((f-E)/tau)
    return epoch+period*(E-e*sin(E))/tau


def evaluate(out):
    summaries, groups, phases, whole, passages = [], [], [], [], []
    for star in SYSTEMS:
        def select(file):
            return [r for r in read(file) if r["pair"] == star]
        gaps = select(out/"curve_weights.csv")
        fits = select(out/"coverage.csv")
        dates = select(HERE/"dates.csv")
        t = [float(row["besselian_year"]) for row in dates]
        period, e, epoch = ELEMENTS[star]
        span = t[-1]-t[0]
        edges = boundaries(len(gaps))
        assert len(t) == len(gaps)+1
        assert [int(r["index"]) for r in dates] == list(range(len(t)))
        assert all(float(row["turn_deg"])*float(gaps[0]["turn_deg"]) > 0 for row in gaps)
        wide = max(range(len(gaps)), key=lambda i: abs(float(gaps[i]["turn_deg"])))
        actual_wide = (t[wide+1]-t[wide])/span
        print(star, "widest gap", dates[wide]["date_ut"], dates[wide+1]["date_ut"])
        for method in ("triangle", "mean", "two_ends", "circle", "ellipse"):
            w = [float(row[method]) for row in gaps]
            total = sum(w)
            errors = []
            for j, (a, b) in enumerate(zip(edges, edges[1:])):
                assert all(int(row["group"]) == j+1 for row in gaps[a:b])
                share = sum(w[a:b])/total
                actual = (t[b]-t[a])/span
                errors.append(100*(share-actual))
                groups.append(dict(pair=star, method=method, group=j+1, start=a, end=b,
                                   window_est=share, window_actual=actual, error_pp=errors[-1],
                                   full_ellipse_est=sum(w[a:b]) if method=="ellipse" else "",
                                   full_clock_reference=(t[b]-t[a])/period))
            mid = edges[2]
            second = (t[mid]-t[0])*sum(w[mid:])/sum(w[:mid])
            mae = mean(map(abs, errors))
            assert abs(sum(errors)) < 1e-10
            if method in ("triangle", "two_ends", "mean"):
                base = next(row for row in select(HERE/"results"/"summary.csv")
                            if row["method"] == method and row["stride"] == "1")
                assert abs(mae-float(base["share_mae_pp"])) < 1e-10
            row = dict(pair=star, method=method, group_mae_pp=mae, wide_start=wide,
                       wide_est=w[wide]/total, wide_actual=actual_wide,
                       wide_error_pp=100*(w[wide]/total-actual_wide),
                       second_error_days=365.25*(second-(t[-1]-t[mid])))
            summaries.append(row)
            print(method, *(round(row[k],5) for k in
                  ("group_mae_pp","wide_est","wide_actual","wide_error_pp","second_error_days")))
        full = float(fits[0]["fraction"])
        assert abs(full-total) < 1e-12 and fits[0]["skip"] == "none"
        omitted = [float(row["fraction"]) for row in fits[1:]]
        assert len(omitted) == len(t)-2
        ref = [phase(y, period, e, epoch) for y in t]
        for i, (f, E) in enumerate(ref):
            phases.append(dict(**dates[i], old_boundary=int(i in edges),
                               unwrapped_true_deg=degrees(f), direction_diameter=1-cos(f),
                               pass_sense="out" if sin(f)>0 else "back",
                               unwrapped_eccentric_deg=degrees(E), major_axis_diameter=1-cos(E),
                               clock_since_start=(t[i]-t[0])/period))
        # Quarter marks of the direction diameter, including poles and ridge.
        for j in range(17):
            angle = acos(1-min(j, 16-j)/4)
            if j > 8:
                angle = tau-angle
            for lap in (0, 1):
                f = angle+lap*tau
                if j == 16 or not (ref[0][0] < f < ref[-1][0]):
                    continue
                y = crossing(f, period, e, epoch)
                i = next(k for k in range(len(gaps)) if t[k] <= y <= t[k+1])
                assert abs(phase(y, period, e, epoch)[0]-f) < 1e-11
                passages.append(dict(pair=star, diameter=min(j,16-j)/4, angle=degrees(f),
                                     besselian_year=y, before=i, after=i+1, in_widest=int(i==wide)))
        whole.append(dict(pair=star, sky_deg=sum(abs(float(g["turn_deg"])) for g in gaps),
                          plane_deg=degrees(ref[-1][0]-ref[0][0]),
                          published_period=period, duration=span, clock_reference=span/period,
                          ellipse_fraction=full, ellipse_period=span/full,
                          omit_one_min=min(omitted), omit_one_max=max(omitted)))
        print(whole[-1])
    for name, rows in [("scores",summaries), ("groups",groups), ("phases",phases),
                       ("orbits",whole), ("crossings",passages)]:
        save(out/(name+".csv"),rows)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("out", type=Path)
    evaluate(parser.parse_args().out)

