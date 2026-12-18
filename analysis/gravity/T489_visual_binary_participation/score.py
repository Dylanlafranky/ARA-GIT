"""Evaluate the frozen geometry against the separate Besselian-year record."""
import argparse
import json
from datetime import date
from pathlib import Path
from statistics import mean
from geometry import HERE, SYSTEMS, METHODS, hashes, read, save, positions


def evaluate(out):
    assert hashes(out) == json.loads((out/"freeze.json").read_text(encoding="utf-8"))
    weights = read(out/"weights.csv")
    estimates = read(out/"estimates.csv")
    scores, arcs, gaps = [], [], []
    audit = {}
    for system in SYSTEMS:
        rows = [r for r in read(HERE/"dates.csv") if r["pair"] == system]
        y = [float(r["besselian_year"]) for r in rows]
        dates = [date.fromisoformat(r["date_ut"]) for r in rows]
        assert [int(r["index"]) for r in rows] == list(range(len(positions(system))))
        assert all(b > a for a, b in zip(y, y[1:]))
        calendar_gap = max(abs((d-dates[0]).days-(t-y[0])*365.25) for t,d in zip(y,dates))
        assert calendar_gap < 1
        dur = y[-1]-y[0]
        for step in (1, 2):
            sel = lambda r: r["pair"] == system and int(r["stride"]) == step
            w = [r for r in weights if sel(r)]
            turns = [float(r["turn_deg"]) for r in w]
            values = {}
            for method in METHODS:
                key = "start_weight" if method == "start" else method
                tag = dict(pair=system, stride=step, method=method)
                block = [r for r in estimates if sel(r) and r["method"] == method]
                cut = int(block[1]["end"])
                c1 = y[cut]-y[0]
                c2 = y[-1]-y[cut]
                ref = float(block[0]["parent_share_of_child"])
                estimated_c2 = c1*(1-ref)/ref
                errors, local_errors, individual = [], [], []
                for row in block:
                    i, j = int(row["start"]), int(row["end"])
                    child_duration = c1 if int(row["child"]) == 1 else c2
                    share = float(row["share_of_parent"])
                    actual = (y[j]-y[i])/dur
                    errors.append(100*(share-actual))
                    local_errors.append(100*(float(row["share_within_child"])-(y[j]-y[i])/child_duration))
                    arcs.append(dict(**row, date1=dates[i], date2=dates[j], target=actual,
                                     target_child_share=child_duration/dur,
                                     target_within_child=(y[j]-y[i])/child_duration,
                                     error_pp=errors[-1], local_error_pp=local_errors[-1]))
                total = sum(float(r[key]) for r in w)
                for row in w:
                    i, j = int(row["start"]), int(row["end"])
                    pred = float(row[key])/total
                    actual = (y[j]-y[i])/dur
                    individual.append(100*(pred-actual))
                    gaps.append(dict(**tag, start=i, end=j, date1=dates[i], date2=dates[j],
                                     turn_deg=row["turn_deg"], share=pred, target=actual,
                                     error_pp=individual[-1], scaled_days_error=individual[-1]*dur*3.6525))
                assert abs(sum(errors)) < 1e-10 and abs(sum(individual)) < 1e-10
                result = dict(**tag, n_gaps=len(w), parent_years=dur,
                              share_mae_pp=mean(map(abs,errors)), worst_share_pp=max(map(abs,errors)),
                              gap_mae_pp=mean(map(abs,individual)), local_mae_pp=mean(map(abs,local_errors)),
                              child1_years=c1, child2_years=c2, child2_est_years=estimated_c2,
                              child2_error_days=(estimated_c2-c2)*365.25)
                scores.append(result)
                values[method] = result["share_mae_pp"]
                print(system, step, method, *(f"{v:.4f}" for v in
                      (values[method], result["worst_share_pp"], result["gap_mae_pp"],
                       result["child2_error_days"])))
            m = values["two_ends"]
            audit[f"{system}-{step}"] = dict(
                correct_to_one_point=m <= 1, beats_equal=m < values["equal"],
                beats_angle=m < values["angle"], helps_over_mean=m < values["mean"],
                beats_triangle=m < values["triangle"], max_turn_deg=max(map(abs,turns)),
                reversal=min(turns) < 0 < max(turns), calendar_check_days=calendar_gap)
    audit["primary_pass"] = all(audit[f"{s}-1"][k] for s in SYSTEMS
                                for k in ("correct_to_one_point","beats_equal","beats_angle"))
    audit["difference_helps_both"] = all(audit[f"{s}-1"]["helps_over_mean"] for s in SYSTEMS)
    save(out/"summary.csv", scores)
    save(out/"arcs.csv", arcs)
    save(out/"gaps.csv", gaps)
    with (out/"audit.json").open("x", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    evaluate(parser.parse_args().out)
