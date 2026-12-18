"""T489. Estimate arc shares from ordered HST positions only. No dates."""
import argparse
import csv
import hashlib
import json
from math import cos, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYSTEMS = ("Sirius", "Procyon")
METHODS = ("equal", "angle", "no_angle", "start", "mean", "two_ends", "triangle")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def positions(system):
    rows = [r for r in read(HERE/"positions.csv") if r["pair"] == system]
    assert [int(r["index"]) for r in rows] == list(range(len(rows)))
    return [(i, float(r["rho_arcsec"]), float(r["pa_deg"])) for i, r in enumerate(rows)]


def take(points, stride):
    chosen = points[::stride]
    if chosen[-1] != points[-1]:
        chosen.append(points[-1])
    return chosen


def boundaries(n):
    return [(j*n + 2)//4 for j in range(5)]


def geometry(points):
    rows = []
    edges = boundaries(len(points)-1)
    for k, ((i, u, angle1), (j, v, angle2)) in enumerate(zip(points, points[1:])):
        turn = (angle2-angle1+180) % 360-180
        h = radians(abs(turn))
        assert 0 < abs(turn) < 180 and min(u, v) > 0
        width = ((u+v)/2)**2
        diff = ((u-v)/2)**2
        weight = (width+diff)*h
        assert abs(weight - h*(u*u+v*v)/2) < 1e-12
        # Independent triangle check using sky-plane coordinates.
        x1, y1 = u*cos(radians(angle1)), u*sin(radians(angle1))
        x2, y2 = v*cos(radians(angle2)), v*sin(radians(angle2))
        triangle = abs(x1*y2-x2*y1)
        assert abs(triangle - u*v*sin(h)) < 1e-12
        block = next(d for d in range(4) if edges[d] <= k < edges[d+1])
        rows.append(dict(start=i, end=j, child=block//2+1, grandchild=block+1,
                         turn_deg=turn, equal=1, angle=h, no_angle=width+diff,
                         start_weight=u*u*h, mean=width*h, two_ends=weight, triangle=triangle))
    return rows


def nest(blocks):
    assert len(blocks) == 4 and min(blocks) > 0
    child = [sum(blocks[:2]), sum(blocks[2:])]
    total = sum(child)
    for j, amount in enumerate(blocks):
        part = child[j//2]/total
        local = amount/child[j//2]
        full = part*local
        assert abs(full-amount/total) < 1e-14
        yield dict(child=j//2+1, grandchild=j+1, parent_share_of_child=part,
                   share_within_child=local, share_of_parent=full, te_parent=2*full)


def hashes(out):
    files = [HERE/name for name in ("PLAN.md", "positions.csv", "geometry.py")]
    files += [out/"weights.csv", out/"estimates.csv"]
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


def prepare(out):
    out.mkdir(exist_ok=False)
    weights, estimates = [], []
    for system in SYSTEMS:
        for step in (1, 2):
            mark = dict(pair=system, stride=step)
            rows = geometry(take(positions(system), step))
            weights.extend(dict(**mark, **r) for r in rows)
            for method in METHODS:
                col = "start_weight" if method == "start" else method
                amounts = [sum(r[col] for r in rows if r["grandchild"] == j) for j in range(1, 5)]
                for part in nest(amounts):
                    tag = [r for r in rows if r["grandchild"] == part["grandchild"]]
                    estimates.append(dict(**mark, method=method, start=tag[0]["start"],
                                          end=tag[-1]["end"], **part))
    save(out/"weights.csv", weights)
    save(out/"estimates.csv", estimates)
    with (out/"freeze.json").open("x", encoding="utf-8") as f:
        json.dump(hashes(out), f, indent=2)
    print(len(estimates), "arc share estimates")
    print(hashes(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    prepare(parser.parse_args().out)
