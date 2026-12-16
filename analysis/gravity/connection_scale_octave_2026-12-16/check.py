"""Two moving radii and two light directions. Python 3.9+, standard library.

Read T487's saved background. All speeds below are proper-distance rates per
cosmic time in units of c. The two surfaces are mathematical markers.
"""
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "dark_sector" / "T487_nested_cuts" / "results"


def load(name):
    with (SOURCE / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write(name, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def gap_rates(s, k, q):
    # R_in = s R_H, R_out = k R_in. Launch at the same cosmic time.
    inner_speed, outer_speed = s*(1+q), k*s*(1+q)
    light_out, light_in = s+1, k*s-1
    # Positive means that distance to the light's target initially increases.
    return dict(inner_boundary=inner_speed, outer_boundary=outer_speed,
                light_out=light_out, light_in=light_in,
                outward_gap=outer_speed-light_out, inward_gap=light_in-inner_speed)


def integrate(fn, left, right, n):
    assert n % 2 == 0
    h = (right-left)/n
    return h/3*(fn(left)+fn(right)+math.fsum(
        (2 + 2*(j%2))*fn(left+j*h) for j in range(1,n)))


def paths(n):
    # u = a_at_ridge/a, runs from 1 at launch down to 0 in the infinite future.
    # Comoving lengths in units of the Hubble radius in comoving units at launch.
    def d(u):
        return math.sqrt(3/(1+2*u**3))

    def gaps(u):
        travel = integrate(d, u, 1, n)
        inner = u*d(u)
        return 2*inner-(1+travel), (2-travel)-inner

    lo, hi = 0., 1.
    for _ in range(55):
        u = (lo+hi)/2
        if gaps(u)[0] > 0:
            hi = u
        else:
            lo = u
    u_cross = (lo+hi)/2
    assert abs(gaps(u_cross)[0]) < 1e-12
    lo, hi = 0., 1.
    for _ in range(55):
        u = (lo+hi)/2
        if integrate(d, u, 1, n) > .5:
            lo = u
        else:
            hi = u
    u_meet = (lo+hi)/2
    assert abs(integrate(d, u_meet, 1, n)-.5) < 1e-12
    assert 1 > u_meet > u_cross > 0
    reach = integrate(d, 0, 1, n)
    assert reach < math.sqrt(3) < 2
    return dict(a_meet_over_a_launch=1/u_meet, a_cross_over_a_launch=1/u_cross,
                total_comoving_reach=reach, final_inward_gap=gaps(0)[1])


def main():
    fixed, = [r for r in load("budgets.csv") if r["case"] == "fixed_BL8"]
    m = float(fixed["normalized_M"])
    v = 1-m
    a0 = (m/(2*v))**(1/3)
    h = lambda a: math.sqrt(m/a**3+v)
    table = []
    errors = []
    for row in load("handovers.csv"):
        a = float(row["a"])
        q = float(row["q"])
        assert abs(h(a)-float(row["H_over_H0"])) < 1e-12
        assert abs(q - (m/a**3-2*v)/(2*h(a)**2)) < 1e-12
        # Independent numerical d(c/H)/dt from the same expansion model.
        step = 1e-5*a
        dt = integrate(lambda b: 1/(b*h(b)), a-step, a+step, 12)
        measured = (1/h(a+step)-1/h(a-step))/dt
        errors.append(abs(measured-(1+q)))
        rates = gap_rates(1., 2., q)
        assert abs(rates["outward_gap"]-2*q) < 1e-12
        assert abs(rates["inward_gap"]+q) < 1e-12
        table.append(dict(event=row["event"], z=float(row["z"]), x_P=float(row["x_P"]),
                          q=q, **rates))
    assert max(errors)<1e-8
    match, = [r for r in table if max(abs(r["outward_gap"]),abs(r["inward_gap"])) < 1e-10]
    assert match["event"] == "acceleration" and abs(match["x_P"]-1) < 1e-12
    assert abs(1/(1+match["z"])-a0) < 1e-12
    write("launch_rates.csv", table)
    grid = []
    for s in (.5, 1., 2.):
        for k in (1.5, 2., 3.):
            rates = gap_rates(s, k, 0)
            assert (rates["inward_gap"] == rates["outward_gap"] == 0) == (s*(k-1)==1)
            grid.append(dict(inner_in_Hubble_radii=s, ratio=k, **rates))
    write("radii_at_ridge.csv", grid)
    rough, fine = paths(128), paths(1024)
    assert max(abs(fine[k] - rough[k]) for k in fine) < 1e-8
    # Check the same null paths in the original scale factor via w=1/a.
    scale = a0*h(a0)
    def travel_by_w(w):
        return scale * integrate(lambda y: 1/math.sqrt(m*y**3+v), w, 1/a0, 1024)
    w = 1/(a0*fine["a_cross_over_a_launch"])
    assert abs(2*scale*w/math.sqrt(m*w**3+v)-1-travel_by_w(w)) < 1e-10
    assert abs(travel_by_w(1/(a0*fine["a_meet_over_a_launch"]))-.5) < 1e-10
    assert abs(travel_by_w(0) - fine["total_comoving_reach"]) < 1e-10
    result = dict(model="T487 fixed_BL8 (flat matter + constant vacuum)",
                  rows=len(table), max_abs_radius_rate_error=max(errors),
                  a_launch=a0, a_meet=a0*fine["a_meet_over_a_launch"],
                  a_cross=a0*fine["a_cross_over_a_launch"], **fine)
    (HERE / "paths.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
