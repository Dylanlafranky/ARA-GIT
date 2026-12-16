"""Read-only reconstruction of the ant examples in Terra's 15 December note.
Run with Python 3.10+. Only the original T486 CSV and standard library are used.
"""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] / "analysis/ants/T486_fullness"
          / "elife-77659-fig2-data1-v1.csv")
DIGEST = "9b5b7417e7a440f51af1ad1ab135defd68171a70d8ce69245eb11761cfbbb39c"


def direction(change):
    return "inward" if change > 0 else "outward" if change < 0 else "same"


def read_trips():
    assert sha256(SOURCE.read_bytes()).hexdigest() == DIGEST
    trips = defaultdict(list)
    with SOURCE.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            key = row["Experiment"], int(row["Forager ID"]), int(row["Trip number"])
            ant = float(row["Forager's Crop after Interaction"])
            colony = float(row["Colony State"])
            trips[key].append(dict(line=line, n=int(row["Number of Interaction"]),
                                   t=float(row["Time [sec]"]), loc=int(row["Location bin"]),
                                   d=float(row["Distance from entrance"]), x=2*ant/(ant+colony)))
    for rows in trips.values():
        rows.sort(key=lambda r: r["n"])
        assert [r["n"] for r in rows] == list(range(1, len(rows)+1))
    return trips


def main():
    trips = read_trips()
    assert len(trips) == 182 and sum(map(len, trips.values())) == 896
    visits = defaultdict(list)
    changes = Counter()
    kept = previous = 0
    for key, rows in trips.items():
        # Same full-trip timestamp screen as the T486 sensitivity study.
        if any(b["t"] <= a["t"] for a, b in zip(rows, rows[1:])):
            continue
        kept += 1
        for a, b in zip(rows, rows[1:]):
            previous += 1
            if not 0.9 <= b["x"] <= 1.1:
                continue
            assert min(a["d"], b["d"]) > 0
            y = 2*b["d"]/(a["d"]+b["d"])
            arrival = direction(b["loc"]-a["loc"])
            changes[arrival, direction(y-1)] += 1
            if arrival != "same":
                assert arrival == direction(y-1)
                visits[key, b["loc"]].append(dict(b, before=a["loc"], y=y, arrival=arrival))

    # No next step or direction label in the pairing or ranking criteria.
    pairs = [(key, a, b) for (key, loc), group in visits.items()
             for a, b in combinations(group, 2) if a["arrival"] != b["arrival"]]
    pairs.sort(key=lambda p: abs(p[1]["x"]-p[2]["x"]))
    involved = {r["line"] for _, a, b in pairs for r in (a, b)}
    print("Trips, rows with a predecessor, near ridge, near and changed bin:",
          kept, previous, sum(changes.values()), sum(map(len, visits.values())))
    print("Arrival by bin and by distance:", dict(changes))
    print("Pairs, distinct exchanges, trips, ants:", len(pairs), len(involved),
          len({k for k, a, b in pairs}), len({k[:2] for k, a, b in pairs}))
    print("Pairs on same side of the fullness ridge:",
          sum((a["x"]-1)*(b["x"]-1) > 0 for k, a, b in pairs))
    for key, a, b in pairs:
        print(key, "bin", a["loc"], "exchanges", a["n"], b["n"],
              "absolute x gap", round(abs(a["x"]-b["x"]), 6))

    # Only now look up the next exchange location. No inference about exits.
    print("Experiment/ant/trip, line, exchange, x, y, previous/current/next bin")
    for (key, loc), group in sorted(visits.items()):
        for r in group:
            if r["line"] in involved:
                rows = trips[key]
                nxt = rows[r["n"]]["loc"] if r["n"] < len(rows) else "?"
                print(key, r["line"], r["n"], round(r["x"], 6), round(r["y"], 6),
                      r["before"], loc, nxt)


if __name__ == "__main__":
    main()
