"""Reconcile the two gap budgets with T487. Read-only, Python 3.9+.

Run check.py first to regenerate the original CSVs if necessary. The gap
and background rows use the same model. This is an algebraic consistency
check, not an observational test of an expansion law.
"""
import csv
from math import isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent
T487 = HERE.parents[1] / "dark_sector" / "T487_nested_cuts" / "results"


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def close(a, b):
    if not isclose(a, b, abs_tol=2e-12, rel_tol=2e-12):
        raise AssertionError((a, b))


def check():
    reference = load(T487 / "handovers.csv")
    rates = load(HERE / "launch_rates.csv")
    if len(reference) != len(rates) or not rates:
        raise AssertionError("Mismatched or missing launch records")
    balances = []
    errors = []
    for ref, row in zip(reference, rates):
        if row["event"] != ref["event"]:
            raise AssertionError("Events in different order")
        close(float(ref["z"]), float(row["z"]))
        # Derive q from the stored density fractions, independently of the
        # speed columns in the local table. Ignore radiation as in T487.
        b, d, v = (float(ref[k]) for k in ("Omega_b", "Omega_d", "Omega_v"))
        q = (b + d - 2*v)/2
        close(q, float(row["q"]))
        close(4*v/(b+d+2*v), float(row["x_P"]))
        vi, vo, plus, minus, out, inward = (
            float(row[k]) for k in ("inner_boundary", "outer_boundary",
                                   "light_out", "light_in", "outward_gap", "inward_gap"))
        close(vi, 1+q)
        close(vo, 2*(1+q))
        close(plus, 2)
        close(minus, 1)
        close(out, vo-plus)
        close(inward, minus-vi)
        close(out, 2*q)
        close(inward, -q)
        close(vo-vi, 1+q)                 # opening of the two marker radii
        close(minus-plus, -1)             # closing of the two rays at launch
        close((vo-vi)+(minus-plus), out+inward)
        errors.append(abs(out+2*inward))
        close(out+2*inward, 0)
        if abs(q) < 1e-12:
            # At q=0 both markers move with the local expansion.
            for terms in [(vo, -vi, -(plus-vi)), (vo, minus-vo, -vi)]:
                for actual, expected in zip(terms, (2, -1, -1)):
                    close(actual, expected)
                close(sum(terms), 0)
            close(float(row["x_P"]), 1)
            balances.append(row["event"])
    if balances != ["acceleration"]:
        raise AssertionError(balances)

    # At a fixed Hubble-radius spacing the balance is shared by many pairs.
    # Read the slopes with two additional q values to compare those pairs.
    controls = load(HERE / "radii_at_ridge.csv")
    cases = []
    for row in controls:
        u = float(row["inner_in_Hubble_radii"])
        w = u*float(row["ratio"])
        def gaps(q):
            return w*(1+q) - (u+1), (w-1) - u*(1+q)

        out, inward = gaps(0)
        close(out, float(row["outward_gap"]))
        close(inward, float(row["inward_gap"]))
        close(out, w-u-1)
        close(inward, w-u-1)
        if abs(out) < 1e-12 and abs(inward) < 1e-12:
            left, right = gaps(-.25), gaps(.25)
            slopes = [(y-x)/.5 for x, y in zip(left, right)]
            close(slopes[0], w)
            close(slopes[1], -u)
            cases.append((u, w, *slopes))
    if cases != [(.5, 1.5, 1.5, -.5), (1., 2., 2., -1.), (2., 3., 3., -2.)]:
        raise AssertionError(cases)
    print(f"{len(rates)} launches. Balance at {balances[0]}.")
    print(f"Max |outward + 2 inward| / c = {max(errors):.3g}")
    print(f"{len(controls)} radius pairs. Balanced pairs and their q slopes:")
    for u, w, m, n in cases:
        print(f"  ({u:g}, {w:g})   ({m:+g}, {n:+g})")


if __name__ == "__main__":
    check()
