"""Retrospective paired contrasts from T499. Print CSV to stdout without changing the archive."""
import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median


def contrasts():
    cells = defaultdict(list)
    with (Path(__file__).parent / "results" / "extra_cycles.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            cells[tuple(int(r[k]) for k in ("cooler", "acc", "valve", "pump"))].append(r)
    settings = sorted({(c, a) for c, a, _, _ in cells})
    if len(settings) != 12:
        raise ValueError("Check the cooler and accumulator settings")
    for c, a in settings:
        for measure in ("V", "FS1"):
            def value(v, p):
                return median(float(r[measure]) for r in cells[c, a, v, p])

            low, valve, pump, high = value(73, 2), value(100, 2), value(73, 0), value(100, 0)
            for end, dv, dp in (("common_start", valve-low, pump-low),
                                ("common_finish", high-pump, high-valve)):
                larger = "equal" if abs(dv) == abs(dp) else "valve" if abs(dv) > abs(dp) else "pump"
                yield (c, a, measure, end, dv, dp, larger)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("cooler", "acc", "measure", "comparison", "valve_change",
                     "pump_change", "larger_absolute_change"))
    writer.writerows(contrasts())
