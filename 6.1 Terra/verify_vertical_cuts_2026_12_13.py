"""Read the July vertical-rock inputs and work one example from MX6.

Run with Python 3.10+, NumPy and SciPy. Use --mx6 FILE for an explicit HDF5
source (requires h5py). With no file, use the archived path if present,
otherwise the six values below. Use --rows to print the grain CSV instead.
Original scripts are parsed as data. No figures or files are written.
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.constants import epsilon_0, mu_0
from scipy.optimize import curve_fit
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
ROCKS = ROOT / "analysis" / "vertical_rocks"
MX = ROOT / "analysis" / "electromagnetism"
G = 6.674e-11  # as used in the July work
REF = 1.5 * 0.1


def inputs(stem, key):
    """Read a top-level data table, including nested literal dicts and names."""
    tree = ast.parse((ROCKS / (stem + ".py")).read_text(encoding="utf-8-sig"))
    tables = {t.id: line.value for line in tree.body if isinstance(line, ast.Assign)
              for t in line.targets if isinstance(t, ast.Name)}

    def decode(node):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id == "dict" and not node.args:
                return {p.arg: decode(p.value) for p in node.keywords}
        if isinstance(node, ast.Dict):
            return {decode(k): decode(v) for k, v in zip(node.keys, node.values)}
        if isinstance(node, ast.Tuple):
            return tuple(map(decode, node.elts))
        if isinstance(node, ast.List):
            return list(map(decode, node.elts))
        if isinstance(node, ast.Name):
            return decode(tables[node.id])
        return ast.literal_eval(node)

    return decode(tables[key])


def eta_sq(y, categories):
    """Unadjusted one-way fraction of total squared variation, as in July."""
    labels = np.array(categories)
    total = np.sum((y - y.mean())**2)
    groups = (y[labels == label] for label in np.unique(labels))
    return sum(len(g) * (g.mean() - y.mean())**2 for g in groups) / total


def sand(name, medium, properties, diameter, density, shear, mode):
    rho, nu, g = (properties[k] for k in ("rho", "nu", "g"))
    rg = (density / rho - 1) * g
    velocity_scale = np.sqrt(rg * diameter)
    star = diameter * (rg / nu**2)**(1/3)
    k = shear / velocity_scale
    fall = rg * diameter**2 / (18 * nu + np.sqrt(0.75 * rg * diameter**3))
    s = fall / shear
    x = 1 + np.tanh(np.log(s) / 2)
    h = 1 / (18 * star**(-1.5) + np.sqrt(0.75))
    x_ref = 2 * h / (h + REF)
    np.testing.assert_allclose([x, x, h, x/(2-x)], [
        2*fall/(fall + shear), 2*h/(h+k), fall/velocity_scale, s
    ], atol=1e-14, rtol=1e-12)
    return dict(system=name, medium=medium, mode=mode, D_mm=1000*diameter,
                rho_grain_kg_m3=density, rho_medium_kg_m3=rho, nu_m2_s=nu,
                g_m_s2=g, u_star_m_s=shear, fall_model_m_s=fall, D_star=star,
                K=k, s=s, x_scenario=x, x_if_K_015=x_ref,
                opposite_sides=int((x-1)*(x_ref-1) < 0))


def grains(emit_rows):
    expanded = "rouse_ara_expanded"
    med = inputs(expanded, "MED")
    data = [sand(n, m, med[m], d, rho, us, mode)
            for n, m, d, rho, us, mode in inputs(expanded, "SYS")]
    if emit_rows:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(data[0]), lineterminator="\n")
        writer.writeheader()
        for row in data:
            writer.writerow({k: (format(v, ".12g") if isinstance(v, (float, np.floating)) else v)
                             for k, v in row.items()})
        return
    initial = [sand(n, str(m["rho"]), m, d, m["rhos"], us, mode)
               for n, m, d, us, mode, _ in inputs("rouse_ara_test", "SYS")]
    for group in (initial, data):
        logs = np.log10([r["s"] for r in group])
        mode = [r["mode"] for r in group]
        medium = [r["medium"] for r in group]
        print(f"{len(group)} examples, {len(set(medium))} media, {len(set(mode))} modes.",
              f"eta^2 of log10(s) by mode {eta_sq(logs,mode):.6f}, medium {eta_sq(logs,medium):.6f}")
    master = "rouse_ara_master_collapse"
    fixed = inputs(master, "MED")
    assert set(fixed) == set(inputs(master, "order"))
    differences = set(med) - set(fixed)
    for m, triple in fixed.items():
        assert triple == tuple(med[m][k] for k in ("rho", "nu", "g"))
    print("Fixed-stage media", len(fixed), "absent from plot", sorted(differences))
    for axis, grid in [("D_mm", np.logspace(-2.3, 0.5, 40)),
                       ("D_star", np.geomspace(0.5, 50, 40))]:
        traces = []
        for rho, nu, g in fixed.values():
            rg = (2650/rho - 1) * g
            d = grid/1000 if axis == "D_mm" else grid/(rg/nu**2)**(1/3)
            us = REF * np.sqrt(rg*d)
            w = rg*d*d/(18*nu + np.sqrt(0.75*rg*d**3))
            traces.append(1 + np.tanh(np.log(w/us)/2))
        print(f"Mean population SD at fixed {axis} = {np.std(traces, axis=0).mean():.9g}")
    k = [r["K"] for r in data]
    changes = [r["system"] for r in data if r["opposite_sides"]]
    print(f"K {min(k):.6f} to {max(k):.6f}. Opposite sides {len(changes)}/{len(data)}", changes)
    for r in data:
        if r["system"] in ("River-mouth delta", "Turbidity current"):
            print(r["system"], {key: round(float(r[key]), 7)
                                for key in ("D_star", "fall_model_m_s", "u_star_m_s",
                                            "K", "x_scenario", "x_if_K_015")})


def shapes():
    bodies = inputs("scurve_rungjump_test", "B")
    other = inputs("map_rocks_real", "BODIES")
    assert bodies == [(n, axes, density) for n, axes, tag, density in other if tag != "R"]
    names = np.array([row[0] for row in bodies])
    a, b, c = np.array([row[1] for row in bodies]).T
    r = (a*b*c)**(1/3)
    x = np.log10(1000*r)
    u, v = c/a, c/b
    np.testing.assert_allclose(u/v, b/a)
    for i, name in enumerate(names):
        if name in ("Mathilde", "Phobos", "Mimas", "Proteus"):
            print(name, f"c/a {u[i]:.6f}  c/b {v[i]:.6f}  b/a {b[i]/a[i]:.6f}",
                  f"relative ellipsoid volume {b[i]*c[i]/a[i]**2:.6f}")

    def logistic(z, lo, hi, center, slope):
        return lo+(hi-lo)/(1+np.exp(-slope*(z-center)))

    def richards(z, lo, hi, center, slope, nu):
        # Exponentially small terms can round to zero in the lower tail.
        with np.errstate(over="ignore"):
            return lo+(hi-lo)/(1+nu*np.exp(-slope*(z-center)))**(1/nu)

    pl = curve_fit(logistic, x, u, p0=[.4, .97, 5.3, 3], maxfev=40000)[0]
    pr = curve_fit(richards, x, u, p0=[.4, .97, 5.3, 3, 1], maxfev=80000,
                   bounds=([.2, .8, 3, .3, .05], [.7, 1.05, 7, 20, 20]))[0]
    print(f"Logistic midpoint {10**(pl[2]-3):.3f} km. Richards inflection",
          f"{10**(pr[2]-3):.3f} km. nu {pr[4]:.6f}")
    for mask in (np.ones(len(r), bool), x < pr[2], x >= pr[2]):
        print(f"n {mask.sum()}, size vs roundness Spearman {spearmanr(x[mask],u[mask])[0]:.6f}")
    ordered = np.sort(r)
    print("Gap around the split in km", ordered[13:15])
    yield_r = np.sqrt(1e7/((2/3)*np.pi*G*2000**2))/1e3
    print(f"10 MPa at density 2000 kg/m^3 gives radius {yield_r:.4f} km")

    spin = inputs("jump2_rotation_test", "BODY")
    eq, pol, h, kg = np.array([j[1:] for j in spin]).T
    m = (2*np.pi/(h*3600))**2*(eq*1000)**3/(G*kg)
    f = 1-pol/eq
    for label, variable in zip(["spin proxy", "radius", "mass"], [m, eq, kg]):
        print(f"Flattening vs {label} Spearman {spearmanr(f,variable)[0]:.6f}")
    mask = np.array([row[0] != "Haumea" for row in spin])
    print(f"Without Haumea {spearmanr(f[mask],m[mask])[0]:.6f}")
    i = list(mask).index(False)
    # Middle semiaxis from the Ortiz et al. (2017) model, omitted by the archived script.
    middle = 852.0
    rv = (eq[i]*pol[i]*middle)**(1/3)
    print(f"Haumea m_a {m[i]:.6f}, R_vol {rv:.4f} km, m_vol {m[i]*(rv/eq[i])**3:.6f}")


def times():
    aged = inputs("wave2_on_ara_scale", "BODIES")
    radii = np.array([item[1] for item in aged])
    order = radii.argsort()
    log_r = np.log10(1000*radii[order])
    build = np.interp(log_r, [-2, 3, 5, 6, 6.8], [3, 4.5, 5.5, 6.5, 7.7])
    loss = np.minimum(np.log10(.3e9) + 1.1*np.log10(2*radii[order]/.8), np.log10(4.6e9))
    ratio = loss - build
    peak = ratio.argmax()
    slopes = [np.polyfit(log_r[s], ratio[s], 1)[0]
              for s in (slice(None, peak + 1), slice(peak, None))]
    angle = 180 - sum(abs(np.degrees(np.arctan(slopes))))
    print(f"Age cap begins at {.4*(4.6/.3)**(1/1.1):.6f} km, sampled peak",
          aged[order[peak]][:2], f"included angle {angle:.4f} degrees")
    for name, tf, td, *_ in inputs("ephemeral_pole_test", "FEATS"):
        ratio = min(td, 4.6e9)/tf
        print(f"{name:20} log10(r) {np.log10(ratio):8.4f}",
              f"archive W3 {1+np.tanh(np.log10(ratio)/3):.6f}",
              f"positive pair {2*ratio/(1+ratio):.6f}")
        if name in ("Sand ripple", "Hillslope boulder"):
            print(f"  Build time {tf*365.25*24*60:.3f} min")


def xy_from_sections(txx, tyy, tzz, txz, tyz):
    """Two directional stress sections. No xy, E, B or flow inputs."""
    energy = -(txx + tyy + tzz)
    k = tzz + energy
    if k <= 0:
        raise ValueError("Need a nonzero common z row in the two-field representation")
    dx = txx + energy - txz**2 / k
    dy = tyy + energy - tyz**2 / k
    if dx < 0 or dy < 0:
        raise ValueError("Expected nonnegative residuals for this exact example")
    return txz * tyz / k, np.sqrt(dx * dy)


def first_cell(explicit):
    # First entry in MX6's output order. In MX4's clamped scheme the previous
    # index is also zero on each axis here, so interpolation leaves it unchanged.
    source = json.loads((MX/"MX6_MAXWELL_STRESS_PHASE_FLIP_RESULTS.json")
                        .read_text(encoding="utf-8-sig"))["source"]
    path = explicit if explicit is not None else Path(source["path"])
    if explicit is not None or path.is_file():
        import h5py
        if hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]:
            raise ValueError("MX6 file hash mismatch")
        with h5py.File(path, "r") as file:
            fields = file["data/200/fields"]
            def field(key):
                parts = [fields[f"{key}/{axis}"] for axis in "xyz"]
                return np.array([float(part[0,0,0])*float(part.attrs["unitSI"]) for part in parts])
            print("MX6 input from SHA-256 matched HDF5")
            return field("E"), field("B")
    print("MX6 input from the transcribed first cell only. No HDF5 verification.")
    return (np.array([-505785.1747072451, 369243.5220977, 136541.72872784693]),
            np.array([-6.591642753910e-05, -5.540451533444e-04, 1.447334291079e-04]))


def mx6(explicit):
    e, b = first_cell(explicit)
    v = np.stack([e*np.sqrt(epsilon_0), b/np.sqrt(mu_0)], axis=1)
    gram = v @ v.T
    stress = gram - (np.trace(gram)/2) * np.eye(3)
    flow = np.cross(e, b) / mu_0
    with (MX/"MX6_MAXWELL_STRESS_PHASE_FLIP_CELLS.csv").open(encoding="utf-8-sig") as f:
        row = next(csv.DictReader(f))
    assert all(row[k] == '0' for k in "xyz")
    np.testing.assert_allclose(np.linalg.eigvalsh(stress),
                               [float(row["stress_eigenvalue_" + j + "_Pa"])
                                for j in ("min", "mid", "max")], rtol=2e-8)
    np.testing.assert_allclose(np.linalg.norm(flow), float(row["poynting_magnitude_W_per_m2"]),
                               rtol=2e-8)
    mid, gap = xy_from_sections(*stress.diagonal(), stress[0,2], stress[1,2])
    side = -np.sign(flow[0]*flow[1])
    selected = mid + side*gap
    np.testing.assert_allclose(selected, stress[0,1], rtol=1e-12)
    print("Stress (Pa)\n", np.array2string(stress, precision=10))
    print("Energy flow (W/m^2)", flow)
    print(f"Two candidates {mid-gap:.10f} and {mid+gap:.10f}, chosen {selected:.10f} Pa")
    # Construct the other possible field pair by reflecting the y row
    # about the z row in the two-dimensional coefficient space.
    reflected = v.copy()
    reflected[1] = 2*(v[1]@v[2])/(v[2]@v[2])*v[2] - v[1]
    alt = reflected @ reflected.T
    alt -= (np.trace(alt)/2)*np.eye(3)
    expect = stress.copy()
    expect[0,1] = expect[1,0] = mid - side*gap
    np.testing.assert_allclose(alt, expect, atol=2e-13, rtol=2e-13)
    print("Reflected pair has exactly the same two sections within roundoff.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", action="store_true", help="print only the sediment CSV")
    parser.add_argument("--mx6", type=Path, help="path to the original simData_200.h5")
    args = parser.parse_args()
    grains(args.rows)
    if not args.rows:
        shapes()
        times()
        mx6(args.mx6)
