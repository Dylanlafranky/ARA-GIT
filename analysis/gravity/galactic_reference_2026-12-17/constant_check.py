"""Retrospective check of the G1 proxies. Run with python -B constant_check.py."""
import sys
from math import hypot, isclose, sqrt
from pathlib import Path

from galactic_reference import C_LIGHT, KPC_M, RAD_S_TO_UAS_YR, galactic_cut

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "Mapping"))
sys.path.insert(0, str(HERE.parent / "earth_moon_sun_2026-12-17"))
from galactic_rotation_phi_test import ROTATION_CURVE
from sky import SUN_GM
from velocity_triangle import states


def local():
    # Radio fit A5 and Gaia EDR3 Galactic X, as in galactic_reference.py.
    r, v, dr, dv, rho = 8.15, 236, 0.15, 7, 0.45
    x, dx = 5.04, 0.35
    c_radio, _, _, drift, _ = galactic_cut(r, v, dr, dv, rho)
    dc_radio = 2*c_radio*sqrt((dv/v)**2 + (dr/r)**2 - 2*rho*(dv/v)*(dr/r))
    g = x*C_LIGHT/RAD_S_TO_UAS_YR
    c_gaia = g/(r*KPC_M)
    frac = hypot(dx/x, dr/r)
    speed = sqrt(g*r*KPC_M)/1000
    assert isclose(c_gaia/c_radio, x/drift)
    print("Using a shared radius. C in s^-2 and equivalent circular speed in km/s")
    print(f"Radio  {c_radio:.5g} +/- {dc_radio:.4g}   {v} +/- {dv}")
    print(f"Gaia   {c_gaia:.5g} +/- {c_gaia*frac:.4g}   {speed:.3f} +/- {speed*frac/2:.3f}")


def galaxy():
    rows = []
    print("Cepheids. R (kpc), v (km/s), C (s^-2), C/S (s^-2 m^-1)")
    for point in ROTATION_CURVE:
        r, v = point["R_kpc"], point["Vc_km_s"]
        s = r*KPC_M
        c = (1000*v/s)**2
        rows.append((r, v, c))
        print(f"{r:5.2f} {v:6.2f} {c:.6g} {c/s:.6g}")
    assert len(rows) == 12 and rows == sorted(rows)
    r0, v0, c0 = rows[0]
    r1, v1, c1 = rows[-1]
    print(f"Outermost vs innermost. S x{r1/r0:.4f}, C /{c0/c1:.4f}, "
          f"C/S /{(c0/r0)/(c1/r1):.4f}, speed change {100*(v1/v0-1):+.3f}%")
    print("Every inner radius whose double is covered, nearest outer bin, "
          "S ratio, C ratio, C ratio at unchanged speed")
    for r, v, c in rows:
        if 2*r <= r1:
            b, w, k = min(rows, key=lambda row: abs(row[0]-2*r))
            assert isclose((k/c)*(b/r)**2, (w/v)**2)
            print(f"{r:.2f} {b:.2f} {b/r:.4f} {k/c:.5f} {(r/b)**2:.5f}")


def solar():
    # Use the same interior times and the same solar GM as pulsar_transfer/verify.py.
    for year in (2016, 2025):
        radii = [hypot(*s) for s, _ in states(year, "sun")[2:-2]]  # km
        c = [SUN_GM/r**3 for r in radii]
        speeds = [r*sqrt(k) for r, k in zip(radii, c)]
        print(f"Sun at Earth, {year}, n={len(radii)}. C {min(c):.6g} to {max(c):.6g} s^-2, "
              f"equivalent circular speed {min(speeds):.4f} to {max(speeds):.4f} km/s")


if __name__ == "__main__":
    local()
    galaxy()
    solar()
