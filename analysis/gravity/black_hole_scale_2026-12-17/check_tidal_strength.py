"""Retrospective check of two tidal strengths at known marginal spheres.

Use only the standard library. Read the original rows without changing them.
The measured sweep enters the comparison only after the calculation.
"""
import csv
from decimal import Decimal as D, localcontext
from pathlib import Path

DATA = Path(__file__).resolve().with_name("results")


def fractional_acceleration(length, t, dt):
    centre = length(t)
    return (length(t + dt) - 2 * centre + length(t - dt)) / (centre * dt**2)


def dust_tides(row, refinement):
    # The marginally bound dust metric gives radial gap dR at fixed time.
    m, a, t = (D(row[key]) for key in ("m", "a", "t"))
    dm = m * D("0.000003") / refinement
    dt = m * D("0.00001") / refinement

    def radius(z, u):
        return (D("4.5") * z * (a*z*z - u)**2)**(D(1)/3)

    def radial_gap(u):
        return radius(m + dm, u) - radius(m - dm, u)

    r2 = radius(m, t)**2
    radial = fractional_acceleration(radial_gap, t, dt)
    sideways = fractional_acceleration(lambda u: radius(m, u), t, dt)
    return radial * r2, sideways * r2


def fluid_tides(row, refinement):
    # Flat homogeneous contraction. Both small lengths follow the scale factor.
    n = 2 / (3 * (1 + D(row["w"])))
    t = n / D(row["H"])
    dt = abs(t) * D("0.00001") / refinement
    tide = fractional_acceleration(lambda u: (-u/n)**n, t, dt) * D(row["R"])**2
    return tide, tide


def carry_across(radial, sideways):
    # Crosswalk 3.5 applied to magnitudes. The signs travel separately.
    strength = abs(radial) + abs(sideways)
    if not strength:
        raise ValueError("The bounded coordinate needs nonzero activity")
    x = 2 * abs(radial) / strength
    r = (strength * x / 2).copy_sign(radial)
    s = (strength * (2 - x) / 2).copy_sign(sideways)
    if max(abs(r - radial), abs(s - sideways)) > strength * D("1e-43"):
        raise ValueError("Reconstruction lost precision")
    return r, s, x


def compare(name, expected_rows, measure, target, refinement):
    errors = []
    with (DATA / name).open(encoding="utf-8", newline="") as src:
        for row in csv.DictReader(src):
            radial, sideways, x = carry_across(*measure(row, refinement))
            denominator = 1 + sideways - radial
            if not denominator:
                raise ValueError("No finite sweep at this crossing")
            estimated = sideways / denominator
            tracked = D(row[target])
            errors.append(abs(estimated / tracked - 1))
            if name == "pressure.csv" and refinement == 1:
                print(f"  w={D(row['w']):.4f}  x={x:.3f}  radial={radial:.6f}  "
                      f"sideways={sideways:.6f}  sweep/c={estimated:.6f}  "
                      f"tracked/c={tracked:.6f}")
    print(f"{name}  refinement {refinement}  {len(errors)} comparisons  "
          f"largest relative difference {max(errors):.4E}")
    # Show the first resolution too. Its steep dust case misses the previous
    # suite's 2e-8 bound. Require that bound at BOTH finer resolutions.
    if len(errors) != expected_rows or (refinement > 1 and max(errors) >= D("2e-8")):
        raise ValueError((name, len(errors), max(errors)))


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 48
        for factor in (1, 2, 4):
            compare("tidal_check.csv", 70, dust_tides, "tracked_sweep", factor)
            compare("pressure.csv", 5, fluid_tides, "perfect_fluid_sweep", factor)
