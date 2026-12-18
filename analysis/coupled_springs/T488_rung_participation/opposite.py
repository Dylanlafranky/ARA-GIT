"""T488B: freeze opposite-side predictions separately, then score them."""
import argparse
import json
from pathlib import Path
from statistics import mean

from predict import increments, nested
# Import the local scorer before wire.py adds the legacy element directory.
from score import Q, GROUPS, score_row
from prepare import digest, hashes, read, save
from wire import HERE, MESHES, Wire, cases

NEW = {"N1": (.92, .92, 1.03, 1.03), "N2": (1.04, .91, .88, 1.02),
       "N3": (.93, 1.06, .89, .98), "N4": (.91, 1.04, 1.06, .87),
       "N5": (1.07, .86, 1.01, .96)}
LENGTHS = [(22, 30, 19, 29), (27, 17, 23, 33), (36, 24, 19, 21), (18, 22, 34, 26)]
METHODS = ("equal", "markers", "two_pulls", "common", "both_only", "opposite", "wire_both")


def trials():
    from wire import LAYOUTS
    for key, mesh, label, group, setting, spring, u in cases():
        yield key, mesh, "prior", group, LAYOUTS[label], spring, u
    for mesh in MESHES:
        for label, sizes in NEW.items():
            spring = Wire(mesh, sizes)
            key = f"{mesh}-{label}-"
            meta = (mesh, "new")
            yield key+"free", *meta, "end", sizes, spring, spring.base
            for code, off in (("plus", 6), ("minus", -6)):
                u = spring.held([0, 2], [off, -off])
                yield key+code, *meta, "holds", sizes, spring, u
            for i, lengths in enumerate(LENGTHS):
                target = [sum(lengths[:j])-100. for j in (1, 2, 3)]
                u = spring.held([0, 1, 2], target-spring.z(spring.base)[1:-1])
                assert max(abs(a-b) for a, b in zip(increments(spring.z(u)), lengths)) < 1e-7
                yield key+f"M{i}", *meta, "matched", sizes, spring, u


def observe(mesh, spring, u):
    def scan(state):
        other = state[2+6*(mesh//2)::6*mesh]*1e6
        assert len(other) == 8
        return [round(float(v), 8) for v in (*spring.z(state), *other)]
    return scan(u), scan(spring.base*.5)


def widths(z, step):
    marks = [round(x/step)*step if step else x for x in z]
    front = increments(marks[:5])
    back = [2*(marks[k+1]-marks[k]) for k in (5, 7, 9, 11)]
    return front, back


def forecast(z, calibration, sizes, step):
    front, back = widths(z, step)
    ref_front, ref_back = widths(calibration, step)
    out = {m: [] for m in METHODS}
    for u, v, bu, bv, size in zip(front, back, ref_front, ref_back, sizes):
        a, s, b = (u+v)/2, (u-v)/2, (bu+bv)/2
        assert b > 0 and abs(a*a+s*s-(u*u+v*v)/2) < 1e-9
        out["equal"].append(1)
        out["markers"].append(u)
        out["two_pulls"].append(u*u/bu)
        out["common"].append(a*a/b)
        out["both_only"].append(a*a+s*s)
        out["opposite"].append((a*a+s*s)/b)
        out["wire_both"].append(size**4*(a*a+s*s))
    for method, weights in out.items():
        if not step or method in ("opposite", "markers", "two_pulls", "common"):
            yield dict(method=method, rounding_um=step, **nested(weights))


def lock(out):
    return {**hashes(out), "OPPOSITE_PLAN.md": digest(HERE/"OPPOSITE_PLAN.md"),
            "opposite.py": digest(HERE/"opposite.py"), "score.py": digest(HERE/"score.py")}


def prepare(out):
    out.mkdir(exist_ok=False)
    inputs, pred = [], []
    for key, mesh, series, group, sizes, spring, u in trials():
        z, cal = observe(mesh, spring, u)
        marks = {f"{label}{t}": value for label, arr in [("z", z), ("b", cal)]
                 for t, value in zip([0, 2, 4, 6, 8, .5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5], arr)}
        inputs.append(dict(case=key, mesh=mesh, series=series, group=group, **marks))
        for step in (0, .1, 1):
            for row in forecast(z, cal, sizes, step):
                pred.append(dict(case=key, **row))
    assert len(inputs) == 249 and len(pred) == len(inputs)*15
    save(out/"markers.csv", inputs)
    save(out/"predictions.csv", pred)
    with (out/"freeze.json").open("x", encoding="utf-8") as f:
        json.dump(lock(out), f, indent=2)
    print("T488B forecasts", len(pred), digest(out/"predictions.csv"))


def score(out):
    assert lock(out) == json.loads((out/"freeze.json").read_text(encoding="utf-8"))
    old = {r["case"]: r for r in read(HERE/"results/targets.csv")}
    inputs = {r["case"]: r for r in read(out/"markers.csv")}
    truth = {}
    for key, mesh, series, group, _, spring, u in trials():
        z, cal = observe(mesh, spring, u)
        saved = [float(x) for x in list(inputs[key].values())[4:]]
        assert max(abs(x-y) for x, y in zip(saved, z+cal)) < 1e-5
        e, error = spring.score_state(u)
        truth[key] = dict(case=key, mesh=mesh, series=series, group=group,
                          total_uJ=e.sum(), work_error=error, **nested(e))
        if series == "prior":
            assert max(abs(truth[key][k]-float(old[key][k])) for k in Q) < 1e-7
    scores = [dict(series=truth[r["case"]]["series"], **score_row(r, truth))
              for r in read(out/"predictions.csv")]
    bins = {}
    for r in scores:
        label = (r["series"], r["mesh"], r["group"], r["method"], r["rounding_um"])
        bins.setdefault(label, []).append(r)
    stats = {}
    for label, rows in bins.items():
        series, mesh, group, method, step = label
        expected = (5, 10, 20) if series == "new" else (6, 14, 28)
        assert len(rows) == expected[GROUPS.index(group)]
        stats[label] = dict(series=series, mesh=mesh, group=group, method=method, rounding_um=step,
                            n=len(rows), mae_pp=mean(s["mae_pp"] for s in rows),
                            worst_pp=max(s["worst_pp"] for s in rows),
                            all_within_2=sum(s["all_within_2"] for s in rows),
                            half_mae_pp=mean(s["half_mae_pp"] for s in rows),
                            local_mae_pp=mean(s["local_mae_pp"] for s in rows))
    def mae(g, m):
        return stats["new", 96, g, m, 0]["mae_pp"]
    gates = {g: mae(g, "opposite") <= 1 and mae(g, "opposite") < mae(g, "equal")
             for g in GROUPS}
    gates["matched_beats_three"] = all(mae("matched", "opposite") < mae("matched", m)
                                        for m in ("markers", "two_pulls", "common"))
    mean_change = max(abs(s["mae_pp"]-stats[series, 96, g, m, 0]["mae_pp"])
                      for (series, mesh, g, m, step), s in stats.items() if step == 0)
    share_change = max(abs(100*(v[k]-truth["96-"+key.split("-",1)[1]][k]))
                       for key, v in truth.items() for k in Q)
    audit = dict(gates=gates, combined=all(gates.values()),
                 beats_wire={g: mae(g, "opposite") < mae(g, "wire_both") for g in GROUPS},
                 work_max_relative=float(max(t["work_error"] for t in truth.values())),
                 max_section_mesh_pp=float(share_change), max_group_mean_mesh_pp=mean_change,
                 resolution_ok=bool(share_change < .1 and mean_change < .1))
    print(json.dumps(audit, indent=2))
    save(out/"targets.csv", list(truth.values()))
    save(out/"scores.csv", scores)
    save(out/"summary.csv", list(stats.values()))
    with (out/"audit.json").open("x", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["prepare", "score"])
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    (prepare if args.action == "prepare" else score)(args.out)
