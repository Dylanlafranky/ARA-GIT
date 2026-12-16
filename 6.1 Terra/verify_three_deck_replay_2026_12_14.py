"""Read-only replay of archived ARA scripts 43 and 108. Requires NumPy and SciPy.

Observe the values that script 43 calculates but omits from its returned summary.
All model inputs, signal processing and classifications come from the originals.
"""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np


ARCHIVE = Path(__file__).resolve().parents[1] / "archive" / "numbered_tests"
HELIX = ARCHIVE / "43_triple_helix_analysis.py"
BOUNDARY = ARCHIVE / "108_death_boundary_event_test.py"


def replay(path):
    with redirect_stdout(StringIO()):
        return runpy.run_path(str(path), run_name="__main__")


def main():
    readings = []

    def observe(frame, event, result):
        if (event != "return" or frame.f_code.co_name != "run_n_phase"
                or frame.f_code.co_filename != str(HELIX) or result is None):
            return
        local = frame.f_locals
        t = local["t"]
        samples_per_second = round(1 / (t[1] - t[0]))
        span = np.ptp(local["composite"][-samples_per_second:])
        readings.append((result, local["sys_cycles"], span))

    old_profiler = sys.getprofile()
    try:
        sys.setprofile(observe)
        model = replay(HELIX)
    finally:
        sys.setprofile(old_profiler)

    print("Script 43 | median rise/fall | cycles scored | last second peak to peak")
    for label, key in [("Baseline", "result_healthy"), ("Full collapse", "result_dead")]:
        # The archive keeps the dictionary returned by each of these two calls.
        signal = model[key]
        (cycles, span), = [(n, a) for r, n, a in readings if r is signal]
        print(f"{label} | {signal['system_ara']:.6f} | {cycles} | {span:.6f}")

    boundary = replay(BOUNDARY)
    print("Script 108 | predicted factor | supplied factor | match | energy_pass")
    print(f"Energy | {boundary['predicted_surge']:.6f} | {boundary['observed_surge']:.1f}"
          f" | {boundary['match_pct']:.2f}% | {boundary['energy_pass']}")


if __name__ == "__main__":
    main()
