"""Orbit-first gravity exercise, 16 Dec 2026. Run with Python 3.9+.

Inputs and assumptions are documented in README.md. No network or packages.
The historical, modern and moon fits do not use any mass or gravity constant.
"""
import csv
import json
import math
from pathlib import Path
from statistics import fmean

HERE = Path(__file__).resolve().parent
DAY, AU, C = 86400, 149597870700, 299792458
SIZE = {"au": AU, "km": 1000}
TIME = {"day": DAY, "year": DAY * 365.25, "historical_year": DAY * 365.26}
TAU = 2 * math.pi


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def write_rows(filename, rows):
    with (HERE / filename).open("w", encoding="utf-8", newline="") as dst:
        w = csv.DictWriter(dst, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load_orbits():
    groups = {}
    for row in read_rows(HERE / "orbits.csv"):
        a = float(row["size"]) * SIZE[row["size_unit"]]
        period = float(row["period"]) * TIME[row["period_unit"]]
        assert a > 0 and period > 0
        groups.setdefault(row["family"], []).append((row["body"], a, period))
    for group in groups.values():
        group.sort(key=lambda item: item[1])
    return groups


def slope(xs, ys):
    x0, y0 = fmean(xs), fmean(ys)
    return (math.fsum((x - x0) * (y - y0) for x, y in zip(xs, ys))
            / math.fsum((x - x0) ** 2 for x in xs))


def period_slope(group):
    return slope([math.log(a) for _, a, t in group],
                 [math.log(t) for _, a, t in group])


def fit_families(groups):
    fits, pairs = [], []
    for name, group in groups.items():
        if len(group) < 3:
            continue
        alpha = period_slope(group)
        adjacent = []
        for (inner, a, t), (outer, b, u) in zip(group, group[1:]):
            alpha_pair = math.log(u / t) / math.log(b / a)
            p_pair = 2 * alpha_pair - 1
            adjacent.append(p_pair)
            pairs.append(dict(family=name, inner=inner, outer=outer,
                              period_slope=alpha_pair, implied_p=p_pair))
        loo = [2 * period_slope(group[:i] + group[i+1:]) - 1
               for i in range(len(group))]
        fits.append(dict(family=name, n=len(group), period_slope=alpha,
                         implied_p=2 * alpha - 1, adjacent_min=min(adjacent),
                         adjacent_max=max(adjacent), leave_one_out_min=min(loo),
                         leave_one_out_max=max(loo)))
    write_rows("family_fits.csv", fits)
    write_rows("neighbour_pairs.csv", pairs)
    return fits


def radial_clock(p, dt, displacement=1e-4):
    """Simulate a test field with g(r)=r^(-p). Same circular orbit for all p.
    Integrate a small disturbance at fixed angular momentum h=1. Interpolate
    the next maximum radius and measure the actual angle traversed to get there.
    """
    def derivative(q):
        r, vr, theta = q
        return (vr, 1 / r**3 - r**(-p), 1 / r**2)

    def add(q, dq, step):
        return tuple(x + step * dx for x, dx in zip(q, dq))

    state = (1 + displacement, 0., 0.)
    for i in range(math.ceil(10 / dt)):
        k1 = derivative(state)
        k2 = derivative(add(state, k1, dt/2))
        k3 = derivative(add(state, k2, dt/2))
        k4 = derivative(add(state, k3, dt))
        delta = [(a + 2*b + 2*c + d)/6 for a, b, c, d in zip(k1, k2, k3, k4)]
        new = add(state, delta, dt)
        if state[1] > 0 >= new[1]:
            frac = state[1] / (state[1] - new[1])
            angle = state[2] + frac * (new[2] - state[2])
            cycles = TAU / angle
            return dict(input_p=p, step=dt, radial_period=(i + frac)*dt,
                        angle_per_radial_return_deg=math.degrees(angle),
                        radial_returns_per_turn=cycles, recovered_p=3 - cycles**2)
        state = new
    raise AssertionError("No radial return")


def point(t, e):
    """Unit semimajor axis, period 2 pi. Only the ellipse and area timing."""
    E = t
    for _ in range(12):
        E -= (E - e*math.sin(E) - t) / (1 - e*math.cos(E))
    return complex(math.cos(E) - e, math.sqrt(1 - e**2) * math.sin(E))


def ellipse(e, h):
    # Five-point second derivative of positions. No force law in the path.
    rs, acc, transverse = [], [], []
    for i in range(360):
        t = TAU * i / 360
        l2, l1, z, u1, u2 = (point(t + j*h, e) for j in (-2, -1, 0, 1, 2))
        az = ((-l2 + 16*l1 - 30*z + 16*u1 - u2) / (12*h*h))
        assert (az / z).real < 0
        rs.append(abs(z))
        acc.append(abs(az))
        transverse.append(abs((az / z).imag) / abs(az / z))
    return dict(e=e, difference_step=h,
                p=-slope(list(map(math.log, rs)), list(map(math.log, acc))),
                tip_acceleration_ratio=acc[0]/acc[180],
                squared_tip_distance_ratio=(rs[180]/rs[0])**2,
                max_transverse_fraction=max(transverse),
                max_abs_error_g_times_r_squared=max(abs(g*r*r - 1)
                                                    for g, r in zip(acc, rs)))


def nested_orbits(groups):
    # First recover the two relative motions. Use the inverse-square
    # interpretation and two-body addition only in this part of the exercise.
    _, a, year = next(row for row in groups["JPL"] if row[0] == "Earth-Moon barycentre")
    _, am, month = groups["Lunar"][0]
    omega, omega_m = TAU/year, TAU/month
    speed = a*omega
    outer, inner = omega**2 * a**3, omega_m**2 * am**3
    fraction = (am / a)**3 * (year / month)**2
    assert math.isclose(fraction, inner/outer, rel_tol=1e-14)
    # The factor here converts relative to solar-only acceleration.
    k_sun = omega**2 * (1 - fraction)
    lunar_ratio = 0.0123
    planet = inner / (1 + lunar_ratio)
    r_earth = 6378100.
    x_pair = 2 * fraction
    g_unsplit, g_split = inner/r_earth**2, planet/r_earth**2
    radial = 2*k_sun * (2*r_earth)
    transverse = -k_sun * (2*r_earth)
    assert math.isclose((C / a)**2 * (speed / C)**2, omega**2, rel_tol=1e-14)
    assert math.isclose(x_pair + (2 - x_pair), 2.)
    # JPL comparison values in m^3/s^2. Used after estimates only.
    mu_sun, mu_earth, mu_moon = 1.32712440041279419e20, 398600.435507e9, 4902.800118e9
    x_ref = 2 * (mu_earth+mu_moon)/(mu_sun+mu_earth+mu_moon)
    g_ref = mu_earth/r_earth**2
    return dict(
        year_days=year / DAY, month_days=month / DAY,
        equivalent_relative_speed_m_s=speed, v_over_c=speed / C,
        relative_K_s_2=omega**2, solar_K_s_2=k_sun,
        solar_g_at_outer_orbit_m_s2=k_sun * a,
        solar_radial_difference_per_Earth_diameter_m_s2=radial,
        solar_transverse_difference_per_Earth_diameter_m_s2=transverse,
        inner_to_outer_K=(year/month)**2, outer_mu_m3_s2=outer, inner_mu_m3_s2=inner,
        x_pair=x_pair, x_sun=2-x_pair, x_pair_reference=x_ref,
        equivalent_solar_reflex_radius_m=fraction * a,
        equivalent_solar_reflex_speed_m_s=fraction * speed,
        x_pair_relative_error_pct=100 * (x_pair/x_ref - 1),
        moon_earth_mass_ratio_supplied=lunar_ratio,
        x_earth_in_pair=2 / (1 + lunar_ratio), x_earth_in_parent=x_pair/(1 + lunar_ratio),
        x_moon_in_parent=x_pair * lunar_ratio/(1 + lunar_ratio),
        x_earth_compactness_cut=4 * planet / (r_earth * C**2),
        earth_radius_m=r_earth, g_no_mass_split_m_s2=g_unsplit, g_split_m_s2=g_split,
        g_reference_m_s2=g_ref, g_no_mass_split_error_pct=100 * (g_unsplit/g_ref - 1),
        g_split_error_pct=100 * (g_split/g_ref - 1),
        lunar_anomalistic_days=27.55455, lunar_apparent_p=3 - (month/DAY/27.55455)**2)


def exoplanet():
    """Follow-up worked example chosen after the initial exercise.

    Keep the 2019 compilation of the two velocities and the separate
    2007 transit solution apart. Uncertainties assume independent errors.
    """
    star, ds = 84.67, .70
    planet, dp = 140000., 10000.
    x = 2 * (star/C) / (star/C + planet/C)
    dx = 2 * math.hypot(planet * ds, star * dp)/(star + planet)**2
    assert math.isclose(x, 2 * star/(star + planet), rel_tol=1e-14)
    assert math.isclose(x + 2 * planet/(star + planet), 2.)
    period, dperiod = 3.52474859 * DAY, .00000038 * DAY
    inc, dinc = math.radians(86.677), math.radians(.060)
    frac_r, dfrac_r = .01377, .00008
    ks, dks = 85.1, 1.
    accel_star = (TAU/period) * (ks/math.sin(inc))  # circular orbit
    gravity = accel_star / frac_r**2
    dg = gravity * math.hypot(dperiod/period, dks/ks, dinc/math.tan(inc),
                              2*dfrac_r/frac_r)
    assert round(gravity, 2) == 9.28 and round(dg, 2) == .15
    return {
        "HD_209458_b_two_speeds": dict(
            K_star_m_s=star, K_planet_m_s=planet, x_star_motion=x,
            x_planet_motion=2-x, x_planet_mass=x, approx_sigma_x=dx,
            x_at_low_planet_speed=2*star/(star+planet-dp),
            x_at_high_planet_speed=2*star/(star+planet+dp)),
        "HD_209458_b_circular_transit_reproduction": dict(
            K_star_m_s=ks, period_days=period/DAY, i_deg=math.degrees(inc),
            planet_radius_over_separation=frac_r,
            acceleration_of_star_m_s2=accel_star, surface_g_m_s2=gravity,
            approx_sigma_g_m_s2=dg, published_g_m_s2=9.28, published_sigma_m_s2=.15)}


def main():
    groups = load_orbits()
    fits = fit_families(groups)
    clocks = [radial_clock(p, dt) for p in (-1, 1, 2) for dt in (.004, .002)]
    assert all(abs(row["recovered_p"] - row["input_p"]) < 1e-6 for row in clocks)
    write_rows("clock_checks.csv", clocks)
    ellipses = [ellipse(e, h) for e in (.01671123, .20563593) for h in (.004, .002)]
    assert all(abs(row["p"] - 2) < 1e-6 and row["max_transverse_fraction"] < 1e-7
               for row in ellipses)
    write_rows("ellipse_checks.csv", ellipses)
    result = nested_orbits(groups)
    (HERE / "exoplanet.json").write_text(json.dumps(exoplanet(), indent=2, allow_nan=False)
                                         + "\n", encoding="utf-8")
    # Optional check against the repository's earlier synthetic series.
    oldpath = HERE.parent.parent / "virial" / "EARTH_ORBIT_VIRIAL_ARA.csv"
    if oldpath.is_file():
        rows = read_rows(oldpath)
        result["archived_series_rows"] = len(rows)
        result["archived_max_radius_difference_au"] = max(
            abs(abs(point(float(row["phase_fraction"]) * TAU, .01671123))
                - float(row["radius_au"])) for row in rows)
    (HERE / "nested.json").write_text(json.dumps(result, indent=2, allow_nan=False)
                                      + "\n", encoding="utf-8")
    for fit in fits:
        print(f"{fit['family']}: p={fit['implied_p']:.6f}")
    print("Clock, path and normalization checks passed. See nested.json.")


if __name__ == "__main__":
    main()
