"""Exploratory calculation following T487. Standard library, no network or file writes."""
from pathlib import Path
import csv
import math

HERE = Path(__file__).resolve().parent
C = 299792458.0        # m/s
G = 6.67430e-11        # as in July
AU = 149597870700.0    # m
MPC = AU * 648000 / math.pi * 1e6
YEAR = 365.25 * 86400


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def speeds():
    # JPL uses mean radii for density, not the equatorial radii in the July CSV.
    planets = rows(HERE / "jpl_planets.csv")
    assert len(planets) == 8
    earth, = [p for p in planets if p["planet"] == "Earth"]
    r0 = float(earth["mean_radius_km"])
    rho0 = float(earth["bulk_density_g_cm3"])
    v0 = float(earth["escape_km_s"])
    print("Planet      diameter km    size only    size + density    JPL   (km/s)")
    errors = []
    for p in planets:
        r = float(p["mean_radius_km"])
        rho = float(p["bulk_density_g_cm3"])
        y = float(p["escape_km_s"])
        plain = v0*r/r0
        scaled = plain*math.sqrt(rho/rho0)
        # Absolute calculation in SI with diameter, density and G only.
        physical = 2*r*math.sqrt(2*math.pi*G*(1000*rho)/3)
        assert abs(physical/y-1) < .002
        if p is not earth:
            errors.append((abs(plain/y-1),abs(scaled/y-1)))
        print(f"{p['planet']:9} {2*r:13.2f} {plain:12.3f} {scaled:17.3f} {y:8.2f}")
    print("Average absolute percentage gaps, seven non-Earth rows:",
          *(round(100*sum(e)/len(e), 5) for e in zip(*errors)))
    # Use the analytic model rather than rounding the Earth speed to 11.19 km/s.
    rho = rho0*1000
    d = 2000*r0
    v = d*math.sqrt(2*math.pi*G*rho/3)
    alpha = C/v
    print(f"Earth sphere {v/1000:.7f} km/s, c/v = {alpha:.3f}")
    print(f"Fixed density at formal u=1: {d*alpha/1e3:.1f} km, {d*alpha/AU:.6f} au")
    print(f"Fixed mass at formal u=1: {1000*d/alpha**2:.5f} mm")
    assert math.isclose(d/alpha**2,4*G*(math.pi*rho*d**3/6)/C**2)
    # Double the diameter while holding bulk density fixed, computing mass afresh.
    mass2 = 4*math.pi*rho*d**3/3
    v2 = math.sqrt(2*G*mass2/d)
    assert math.isclose(v2/v,2) and math.isclose((v2/C)**2/(v/C)**2,4)
    print("Equal-density octave: diameter x2, mass x8, escape speed x2, Connection share x4")
    return rho,d,v


def july():
    print("July reference, local radial escape fraction, lapse, angle, connection, parent projection")
    data = rows(HERE.parent / "GR_NEWTON_ARA_COMPACTNESS_EXAMPLES.csv")
    assert len(data)==4
    for p in data:
        mu, r = float(p["mu_m3_s2"]), float(p["radius_m"])
        beta = math.sqrt(2*mu/r)/C
        lapse = float(p["schwarzschild_lapse_exact"])
        connection = float(p["connection_allocation_proposed"])
        time = float(p["time_allocation_proposed"])
        theta = math.atan2(beta,lapse)
        assert math.isclose(lapse*lapse+beta*beta,1,rel_tol=1e-14)
        assert math.isclose(2*beta**2,connection,rel_tol=1e-14)
        assert math.isclose(2*lapse**2,time,rel_tol=1e-14)
        assert abs(connection-(1-math.cos(2*theta))) < 1e-14
        assert math.isclose(2*math.sin(theta)**2,connection,rel_tol=1e-14)
        print(p["name"],f"{beta:.9g} {lapse:.12g} {math.degrees(theta):.7f} {connection:.9g} {connection/2:.9g}")
    print(f"Connection ridge = c/sqrt(2) = {C/1000/math.sqrt(2):.3f} km/s")


def expansion(earth_density,earth_diameter,earth_speed):
    # Optional comparison with the previous run. This is a dimensional identity.
    t487 = HERE.parents[1] / "dark_sector/T487_nested_cuts/results/budgets.csv"
    fixed, = [r for r in rows(t487) if r["case"] == "fixed_BL8"]
    om = float(fixed["normalized_M"])
    for h in [67.4, 73.0]:
        H = h*1000/MPC
        rho_crit = 3*H*H/(8*math.pi*G)
        dH = 2*C/H
        ratio = (dH/earth_diameter)*math.sqrt(rho_crit/earth_density)
        assert math.isclose(ratio,C/earth_speed,rel_tol=1e-14)
        print(f"H0 {h:.1f}, D_H = {dH/(C*YEAR*1e9):.4f} billion ly, "
              f"rho_crit = {rho_crit:.6g} kg/m^3, product = {ratio:.3f}, "
              f"matter-only diagnostic = {math.sqrt(om):.6f} c")


if __name__ == "__main__":
    earth = speeds()
    july()
    expansion(*earth)
    for k in [1,2]:
        print(f"Plot y = {k}ct, angular opening = {math.degrees(2*math.atan(1/k)):.5f} deg")
