"""Audit the archived Script 43 angles and the existing T472 equality-band file.

The optional --skip-helix path uses the standard library only. The full
Script 43 replay needs NumPy and SciPy. No inputs, models or files are changed.
"""
import argparse
import contextlib
import csv
import io
import math
from pathlib import Path
import runpy


REPO = Path(__file__).resolve().parents[1]
S43 = REPO / "archive/numbered_tests/43_triple_helix_analysis.py"
T472 = REPO / "analysis/irrationality_di_ara/T472_directional_rab_parent_ridge_health"
BAND = T472 / "results/T472_EQUALITY_BAND_SAMPLE.csv"


def angles():
    import numpy as np

    with contextlib.redirect_stdout(io.StringIO()):
        data = runpy.run_path(str(S43), run_name="__main__")
    # The same post-transient x1/x2 projection that compute_helix_metrics uses.
    angle = np.unwrap(np.arctan2(data["x2_ss"], data["x1_ss"]))
    steps = np.diff(angle) / (2 * np.pi)
    forward, backward = steps[steps > 0].sum(), -steps[steps < 0].sum()
    assert np.isclose(forward + backward, data["metrics"]["winding"])
    print(f"Script 43, {len(angle)} sampled angles, in turns")
    print(f"positive {forward:.6f}, negative magnitude {backward:.6f}, "
          f"total {forward + backward:.6f}, net {forward - backward:.6f}")
    print(f"Largest absolute step in turns {abs(steps).max():.6f}")


def section(left, right):
    """Top points A, B, P and contact H on the unnormalised parent diameter."""
    radius = (left + right) / 2
    a = complex(left / 2, left / 2)
    b = complex(left + right / 2, right / 2)
    p = complex(radius, radius)
    h = complex(left, 0)
    return a, b, p, h


def archived_coordinates():
    with BAND.open(encoding="utf-8-sig", newline="") as inp:
        rows = list(csv.DictReader(inp))
    residuals = []
    examples = []
    for line, row in enumerate(rows, 2):
        aa, bb = float(row["a_connection"]), float(row["b_movement"])
        assert row["split"] == "holdout" and float(row["horizon_s"]) == 1.0
        assert abs(aa - bb) <= 0.1
        left, right = aa, 2 - bb
        coherence = 2 - float(row["parent_displacement"])
        a, b, p, h = section(left, right)
        r = p.real
        assert r > 0 and min(left, right) >= 0
        assert abs(a + b - p - h) < 1e-12
        assert abs(((a - h).conjugate() * (b - h)).real) < 1e-12
        assert abs((a - r) - 1j * (b - r)) < 1e-12
        residuals.append(abs(((aa + bb) / 2 - 1)**2 + coherence**2 - r**2))
        examples.append((abs(aa - bb), line, row["event_id"], aa, bb, left/r, coherence))
    assert max(residuals) < 1e-12
    for left, right in [(1, 1), (0.5, 1.5), (1.4, 0.6)]:
        a, b, p, h = section(left, right)
        assert math.isclose(abs(a - h), abs(b - h)) == (left == right)
    print(f"T472, {len(rows)} saved rows from {len(set(x[2] for x in examples))} events")
    print(f"Maximum absolute squared-circle residual {max(residuals):.6g}")
    print("Two closest A = B readings, selected by absolute phase gap only")
    for _, line, event, aa, bb, contact, coherence in sorted(examples)[:2]:
        print(f"Line {line} {event}  A {aa:.6f}  B {bb:.6f}  "
              f"normalised contact {contact:.6f}  native coherence {coherence:.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-helix", action="store_true")
    args = parser.parse_args()
    archived_coordinates()
    if not args.skip_helix:
        angles()
