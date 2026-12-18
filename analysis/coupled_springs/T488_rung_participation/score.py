"""Score the sealed marker predictions against element-level energy sums."""
import argparse
import json
from pathlib import Path
from statistics import mean

from predict import METHODS
from prepare import hashes, marks, read, save
from wire import HERE, MESHES, Wire, cases

Q = ("q1", "q2", "q3", "q4")
GROUPS = ("end", "holds", "matched")


def replay_old():
    """Numerical cross-check against every historical preparation."""
    differences = []
    for row in read(HERE.parent/"T481B_static_feasibility/static_results.csv"):
        s = {"uniform": (1,)*4, "thin ends": (.9, 1, 1, .9),
             "thin centre": (1, .9, .9, 1)}[row["layout"]]
        spring = Wire(int(row["mesh"]), s)
        d = float(row["offset_um"])
        u = spring.held([0, 2], [d, -d])
        e, _ = spring.score_state(u)
        portions = 100*e/e.sum()
        differences.extend(abs(float(row[key+"_pct"]) - value)
                           for key, value in zip(Q, portions))
        assert abs(e.sum()/float(row["total_uJ"]) - 1) < 1e-5
    assert len(differences) == 60 and max(differences) < .001
    return float(max(differences))


def targets(inputs):
    answers = {}
    for key, mesh, label, group, setting, spring, u in cases():
        for name, value in {**marks(spring, u, "z"), **marks(spring, spring.base*.5, "b")}.items():
            assert abs(float(inputs[key][name]) - value) < 1e-5
        e, error = spring.score_state(u)
        left, right = e[:2].sum(), e[2:].sum()
        answers[key] = dict(case=key, mesh=mesh, wire=label, group=group, setting=setting,
                            total_uJ=e.sum(), work_error=error,
                            half1=left/e.sum(), half2=right/e.sum(),
                            **{f"local{i+1}": v/(left if i<2 else right) for i, v in enumerate(e)},
                            **dict(zip(Q, e/e.sum())))
    assert len(answers) == len(inputs) == 144
    return answers


def score_row(r, truth):
    t = truth[r["case"]]
    def errors(fields):
        return [float(100*abs(float(r[k])-t[k])) for k in fields]
    err = errors(Q)
    return dict(case=r["case"], mesh=t["mesh"], group=t["group"], method=r["method"],
                rounding_um=float(r["rounding_um"]), mae_pp=mean(err), worst_pp=max(err),
                all_within_2=int(max(err) <= 2),
                half_mae_pp=mean(errors(["half1", "half2"])),
                local_mae_pp=mean(errors(["local1", "local2", "local3", "local4"])),
                **dict(zip(["error_"+k+"_pp" for k in Q], err)))


def summary(scores):
    def summarise(mesh, group, step, method):
        rows = [s for s in scores if (s["mesh"], s["group"], s["rounding_um"], s["method"])
                == (mesh, group, step, method)]
        assert len(rows) == dict(end=6, holds=14, matched=28)[group]
        return dict(mesh=mesh, group=group, method=method, rounding_um=step, n=len(rows),
                    mae_pp=mean(s["mae_pp"] for s in rows),
                    worst_pp=max(s["worst_pp"] for s in rows),
                    all_within_2=sum(s["all_within_2"] for s in rows),
                    half_mae_pp=mean(s["half_mae_pp"] for s in rows),
                    local_mae_pp=mean(s["local_mae_pp"] for s in rows))
    return {(mesh, group, step, method): summarise(mesh, group, step, method)
            for mesh in MESHES for group in GROUPS for step in (0, .1, 1)
            for method in (METHODS if step == 0 else ("markers", "two_pulls"))}


def floor(truth, inputs):
    bounds = []
    for setting in ("M0", "M1", "M2", "M3"):
        rows = [v for v in truth.values() if v["mesh"] == 96 and v["setting"] == setting]
        z = {tuple(inputs[r["case"]][f"z{i}"] for i in (0, 2, 4, 6, 8)) for r in rows}
        assert len(rows) == 7 and len(z) == 1
        for k in Q:
            lo, hi = sorted(rows, key=lambda r: r[k])[::6]
            bounds.append(dict(setting=setting, section=k, low_wire=lo["wire"], high_wire=hi["wire"],
                               low_pct=float(lo[k]*100), high_pct=float(hi[k]*100),
                               floor_pp=float((hi[k]-lo[k])*50)))
    return bounds


def checks(truth, stats, bounds, archived_max):
    def mae(g, m):
        return stats[96, g, 0, m]["mae_pp"]
    mesh_change = max(abs(100*(float(v[k])-truth["96-"+key.split("-",1)[1]][k]))
                      for key, v in truth.items() for k in Q)
    mean_change = max(abs(r["mae_pp"]-stats[96, g, 0, m]["mae_pp"])
                      for (_, g, step, m), r in stats.items() if step == 0)
    results = {}
    for method in METHODS[1:]:
        groups = {g: mae(g, method) <= 1 and mae(g, method) < mae(g, "equal") for g in GROUPS}
        if method == "two_pulls":
            groups["better_than_markers_under_both_holds"] = all(
                mae(g, method) < mae(g, "markers") for g in GROUPS[1:])
        results[method] = dict(**groups, all_conditions=all(groups.values()))
    opposite = all(min(truth[f"96-{label}-M0"][k] for k in thick)
                   > max(truth[f"96-{label}-M0"][k] for k in thin)
                   for label, thick, thin in [("E", ("q2", "q3"), ("q1", "q4")),
                                              ("C", ("q1", "q4"), ("q2", "q3"))])
    return dict(gates=results, thicker_sections_lead_in_M0=bool(opposite),
                max_marker_only_floor=max(bounds, key=lambda r: r["floor_pp"]),
                work_max_relative=float(max(v["work_error"] for v in truth.values())),
                old_replay_max_pp=archived_max, max_section_mesh_pp=float(mesh_change),
                max_group_mean_mesh_pp=mean_change,
                resolution_ok=bool(mesh_change < .1 and mean_change < .1))


def run(out):
    assert hashes(out) == json.loads((out/"freeze.json").read_text(encoding="utf-8"))
    inputs = {r["case"]: r for r in read(out/"markers.csv")}
    predicted = read(out/"predictions.csv")
    archived_max = replay_old()
    truth = targets(inputs)
    scores = [score_row(r, truth) for r in predicted]
    stats = summary(scores)
    bounds = floor(truth, inputs)
    audit = checks(truth, stats, bounds, archived_max)
    print(json.dumps(audit, indent=2))
    for r in stats.values():
        if r["mesh"] == 96:
            print(r["group"], r["method"], r["rounding_um"],
                  *(round(r[k], 4) for k in ("mae_pp", "worst_pp", "all_within_2")))
    save(out/"targets.csv", list(truth.values()))
    save(out/"scores.csv", scores)
    save(out/"summary.csv", list(stats.values()))
    save(out/"floors.csv", bounds)
    with (out/"audit.json").open("x", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
