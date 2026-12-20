"""Recheck the examples in the reader edition against the saved local records.

Python 3.10+, standard library. This is a read-only check of earlier analyses.
It does not run an experiment, infer sensor traces or refit predictive methods.
"""

import csv
import json
from collections import Counter, defaultdict
from math import acos, degrees, exp, isclose, pi, sqrt
from pathlib import Path
from statistics import mean, median


ROOT = Path(__file__).resolve().parents[2] / "analysis"
SPRING = ROOT / "coupled_springs/T482_quarter_release/results"
BREATH = ROOT / "breath/T491_breath_landmarks"
FLOW = ROOT / "physics_ladder"
SUN = ROOT / "gravity/earth_spin_and_orbit_2026-12-19"
TIDES = ROOT / "gravity/earth_moon_sun_2026-12-17/results"
QTESTS = ROOT / "quantum"
LENS = ROOT / "irrationality_di_ara/T459_parent_time_imprint_multilens/results"


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as fp:
        return list(csv.DictReader(fp))


def document(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def need(condition, why):
    if not condition:
        raise ValueError(why)


def near(a, b, tol=1e-11):
    need(isclose(a, b, abs_tol=tol, rel_tol=0), f"Expected {b}, found {a}")


def spring():
    """Interpolate amounts at a common storage fraction before taking the ratios."""
    which = ("held_outer", "held_inner")
    snapshots = {r["case"]: r for r in read(SPRING / "releases_96.csv")
                 if r["window_ms"] == "0"}
    forecasts = {r["case"]: r for r in read(SPRING / "forecasts.csv")}
    tracks = defaultdict(list)
    for r in read(SPRING / "paths.csv"):
        if r["case"] in which:
            tracks[r.pop("case")].append({k: float(v) for k,v in r.items()})
    table = []
    for key, name in zip(which, ["Ends", "Centre"]):
        meta, series = snapshots[key], tracks[key]
        near(float(meta["moving_share"]), .5, 1e-6)
        total = float(meta["static_uJ"]) * float(meta["retained"])
        near(total, 1.53975, 1e-5)
        near(series[0]["x"], 2, 1e-8)
        a,b = next((a,b) for a,b in zip(series, series[1:]) if a["x"] > 1 >= b["x"])
        f = (a["x"] - 1)/(a["x"] - b["x"])
        def at(col):
            return (1-f)*a[col] + f*b[col]
        near(at("time_ms"), float(meta["ridge_ms"]), .0001)
        need(at("time_ms") < float(meta["time_ms"]), "Handover must follow half storage")
        pair = at("u4_uJ") + at("u5_uJ")
        position, share = 2*at("u5_uJ")/pair, pair/(total/2)
        start = series[0]["u4_uJ"] + series[0]["u5_uJ"]
        if key == "held_outer":
            need(pair < start and share > start/total, "Falling energy and rising fraction")
        table.append((name, f"{position:.5f}", f"{share:.2%}",
                      f"{2*share:.3f} + {2*(1-share):.3f}"))
    need([r[1:3] for r in table] == [("1.45237","31.19%"),("1.45282","20.37%")],
         "T482 balance or participation changed")
    for d, field, expected in [(forecasts, "quarter", .10336), (snapshots, "x", -.00352)]:
        near(float(d[which[1]][field]) - float(d[which[0]][field]), expected, .000005)
    return table


def physics():
    """Separate the complete study summaries from the saved subset of point values."""
    summary = read(FLOW / "ARA_CHILD_PARENT_COMPOSITION_SUMMARY.csv")
    samples = read(FLOW / "ARA_CHILD_PARENT_COMPOSITION_BOUNDED_SAMPLE.csv")
    counts = Counter(r["model"] for r in samples)
    need(len(counts) == 3 and set(counts.values()) == {161}, "Flow subset sizes")
    for r in samples:
        left, join, right = [float(r["flux_"+k]) for k in ("left","interface","right")]
        outside = abs(left) + abs(right)
        direct = 2*(max(-left, 0) + max(right, 0)) / outside
        activity = [float(r[f"child_{i}_total"]) for i in [1, 2]]
        x = [float(r[f"child_{i}_ara"]) for i in [1, 2]]
        g = abs(join)
        near(g, float(r["internal_handover"]))
        near(outside, sum(activity)-2*g)
        composite = (sum(t*u for t,u in zip(activity, x)) - 2*g) / (sum(activity)-2*g)
        near(direct, composite)
        near(direct, float(r["parent_ara_direct"]))
        near(composite, float(r["parent_ara_frozen"]))
    names = {"Classical string energy": "String",
             "Lossless transmission line": "Electrical line",
             "Free Gaussian probability": "Probability"}
    table=[]
    for r in summary:
        need(int(r["planned_samples"]) == int(r["valid_samples"]) == 4097, "Flow count")
        need(0 <= float(r["max_abs_error_frozen"]) < 2.2e-14, "Maximum error")
        raw, weighted, corrected = (float(r["mean_abs_error_"+k])
                                    for k in ["naive", "no_internal", "frozen"])
        need(0 <= corrected < min(raw,weighted), "Errors with internal transfer removed")
        table.append((names[r["model"]], f"{raw:.4f}", f"{weighted:.4f}",
                      f"{corrected*1e16:.2f} × 10⁻¹⁶"))
    need(len(table) == 3, "Expected three flow studies")
    hidden = read(FLOW / "ARA_HIDDEN_OTHER_RESIDUAL_SUMMARY.csv")
    cap, = [r for r in hidden if r["model"] == "Resistive capacitor coupling"]
    need(cap["native_hidden_location"] == cap["predicted_hidden_location"] ==
         "coupling relation" and cap["native_sign"] == cap["predicted_sign"] == "sink",
         "Clean capacitor result")
    return table


def quantum():
    """Test the Landau-Zener model convention and the finite-count identity."""
    path = read(ROOT / "quantum/LANDAU_ZENER_ARA_PATH.csv")
    outcomes = read(ROOT / "quantum/LANDAU_ZENER_ARA_OUTCOMES.csv")
    need((len(path), len(outcomes)) == (11, 9), "Quantum crosswalk rows")
    def x(g, v, t):
        return 1 + v*t / sqrt((v*t)**2 + 4*g*g)
    for r in path:
        t = float(r["time"])
        near(x(.5, 1, t), float(r["ara_structural_path"]))
        near(x(.5, 1, t), x(1, 2, t))
    probs={}
    for r in outcomes:
        gamma = float(r["gamma_g2_over_hbar_v"])
        probs[gamma] = float(r["probability_handover_adiabatic"])
        near(probs[gamma], 1 - exp(-2*pi*gamma))
    need([f"{probs[g*g/v]:.2%}" for g,v in ((.5,1),(1,2))] == ["79.21%","95.68%"],
         "Landau-Zener transfer probabilities")

    parts = read(ROOT / "hydrogen/T498_hydrogen_family/partitions.csv")
    need(len(parts) == 24 and {r["repulsion"] for r in parts} == {"0","1"}, "H partitions")
    for r in parts:
        p = [float(r["p"+str(i)]) for i in range(3)]
        near(sum(p), 1)
        xbar = p[1]+2*p[2]
        var = sum(prob*(n-xbar)**2 for n,prob in enumerate(p))
        near(xbar, float(r["x"]))
        near(2*p[1], float(r["pair_x"]))
        near(2*var, float(r["delta"]))
        near(2*p[1]+2*var, 2*xbar*(2-xbar))
        need(abs(float(r["total"]) - float(r["total_from_curve"])) < 6e-13,
             "T498 combined residual")

def breath():
    earlier = {(r["method"],float(r["mark"])):r for r in
               read(BREATH / "confirmation/summary.csv")
               if r["direction"]=="both" and r["setting"]=="main"}
    need([f"{float(earlier[k]['hit250']):.1%}" for k in
          (("same",1),("repeat",0),("same",.45),("same",.50),("same",.55))] ==
          ["44.7%","49.3%","37.9%","39.4%","41.1%"], "T491 first comparison")
    coef = document(BREATH / "shape_train/timing.json")["coeff"]
    sides = ("rise", "fall")
    need([f"{coef[k]['rem19']:.2%}" for k in sides] == ["45.85%","64.91%"],
         "T491B coefficients")
    profiles = read(BREATH / "shape_later/profiles.csv")
    crossings = {k:median(float(r["midpoint_time"]) for r in profiles if r["direction"]==k)
                 for k in sides}
    need([f"{crossings[k]:.1%}" for k in sides] == ["55.9%","32.0%"], "T491B times")
    curve=read(BREATH / "chart/profile.csv")
    for side in sides:
        points = [r for r in curve if r["side"]==side]
        need(len(points)==201, "Profile sample count")
        for i,r in enumerate(points):
            near(float(r["fraction"]), i/200)
            near(float(r["ridge_time"]), crossings[side])
            need(0 <= float(r["lower"]) <= float(r["midpoint"]) <= float(r["upper"]) <= 2,
                 "Profile order")
        near(float(points[100]["midpoint"]),median(float(r["midpoint_position"])
                for r in profiles if r["direction"]==side))
    matched = defaultdict(dict)
    for r in read(BREATH / "shape_later/evaluation.csv"):
        if r["direction"] == "both" and float(r["mark"]) == 1:
            rate = int(r["success"])/int(r["n"])
            near(rate, float(r["rate"]))
            matched[r["record"]][r["method"]] = rate
    need(len(matched)==20, "T491B participants")
    later=read(BREATH / "validation/audit.csv")
    need(len(later)==20 and {r["record"] for r in later} == set(matched), "Audit records")
    for r in later:
        p=matched[r["record"]]
        near(float(r["adjusted"]),p["shape"])
        near(p["circle"],p["linear"])
        p["median"] = float(r["median_repeat"])
    adjusted = [r for r in read(BREATH / "shape_later/evaluation.csv")
                if (r["direction"],float(r["mark"]),r["method"])==("both",1,"shape")]
    need([sum(int(r[k]) for r in adjusted) for k in ("n","available","success")]==
         [5844,5459,3347], "Pooled turns")
    table = []
    for key,label in [("circle","Half the previous duration after crossing"),
                      ("repeat","Repeat the last duration from the start"),
                      ("median","Median of the last three durations"),
                      ("shape","Separate timing for rise and fall")]:
        score = mean(p[key] for p in matched.values())
        better = sum(p["shape"] > p[key] for p in matched.values())
        table.append((label,f"{score:.1%}",f"{better} of 20" if key != "shape" else "Reference"))
    need([r[1] for r in table]==["45.3%","50.4%","53.7%","55.8%"] and
         [r[2] for r in table[:3]]==["20 of 20","17 of 20","11 of 20"], "T491B comparisons")
    return table


def sky():
    future = read(TIDES / "turn_levels.csv")
    for key, numbers in (("annual_low",(27,30)),("ratio_low",(38,398))):
        lows=[float(r["from_motion"]) for r in future if r["event"]==key and
              1930<=int(r["year"])<=1959]
        need((sum(abs(v/1.75-1)<=.01 for v in lows),len(lows))==numbers, "Tides "+key)
    date, = [r for r in future if r["event"]=="ratio_low" and r["tdb"].startswith("1996-01-05")]
    near(float(date["reference"]),1.74988,.000005)
    fine=document(TIDES/"relative_scale.json")["fine_1996-01-05"]
    for k in ("distance_ratio", "signed_radial_velocity_ratio"):
        near(fine["turn"][k],361.82,.005)
    need([round(r["signed_radial_velocity_ratio"],2) for r in fine["crossings"]]==[8.42,-11.99],
         "Signed velocities away from the turn")
    near(2*1.75/(1+1.75),14/11)
    model=document(SUN/"summary.json")["mean_model"]
    rate=360/model["spins_per_year"]
    near(rate,model["degrees_per_earth_spin"])
    near(2*rate,model["two_tip_degrees"])
    near(rate,.983,.0005)
    near(2*rate,1.966,.0005)
    near(model["signed_inside_roll_spins"],-23455,.5)
    wall=document(SUN/"moving_parent.json")
    near(wall["required_wall_days"],359.656,.0005)
    near(wall["two_tips_degrees_per_spin"],1.99645,.000005)
    near(wall["spin_count_if_exact_two_tip_rule"],365.596,.0005)

    rows = read(SUN / "landmark_cycles.csv")
    def group(frame, method="quarter_half"):
        return {int(r["cycle"]):r for r in rows if r["frame"]==frame and
                r["method"]==method and r["cycle"].isdigit()}
    e=group("earth")
    em=group("earth_moon_centre")
    ctrl=group("earth_moon_centre","centre45")
    same=sorted(set(e)&set(em))
    need(len(e)==26 and same == list(range(1,26)) and set(ctrl)==set(em), "Paired orbits")
    arc=4*(60-degrees(acos(.75)))
    near(arc,74.36,.005)
    near(arc/360*100,20.66,.005)
    # Exclude the overlapping January 2024 illustration.
    for row in [*e.values(),*em.values()]:
        estimate=sum(float(row[f"strip_{k}_spins"]) for k in range(1,5))*360/arc
        near(estimate,float(row["estimate_spins"]),1e-9)
        for field,err in (("estimate_spins","error_minutes"),("eight_spins","eight_error_minutes")):
            diff=float(row[field])-float(row["actual_spins"])
            near(diff*86164.09054/60, float(row[err]), 1e-6)
    for name,value,tol in (("estimate_spins",366.228,.0005),("actual_spins",366.256,.0005),
                           ("error_minutes",41.20,.005),("eight_error_minutes",23.66,.005)):
        near(mean(abs(float(r[name])) for r in e.values()),value,tol)
    near(mean(float(r["actual_spins"]) for r in e.values()) -
         wall["spin_count_if_exact_two_tip_rule"],.661,.0005)
    def score(group,field):
        return f"{mean(abs(float(group[i][field])) for i in same):.2f}"
    table=[]
    for label,key in [("Four durations","error_minutes"),("+ eight distances and ellipse","eight_error_minutes")]:
        table.append((label,score(e,key),score(em,key)))
    need([r[1:] for r in table]==[("42.59","42.38"),("23.16","1.90")] and
         score(ctrl,"eight_error_minutes")=="0.44", "Matched period errors")
    return table


def reversals():
    """Different tests of the flip, with different outcomes and scales."""
    results = document(QTESTS/"Q22B_WILLOW_FLIP_VERTICAL_RESULTS.json")
    gates = results["gates"]
    need(sum(gates.values()) == results["gate_count_passed"] == 1 and
         len(gates) == results["gate_count_total"] == 13, "Q22B criteria")
    need(gates["count_changes_mean_auroc_by_less_than_0_01"], "Q22B only positive check")
    metrics = read(QTESTS/"Q22B_WILLOW_FLIP_VERTICAL_METRICS.csv")
    scores = []
    for model, target in (("flip_vertical_both", .4984), ("unflipped_control", .4992)):
        subset = [r for r in metrics if r["split"]=="holdout" and r["model"]==model]
        need(sorted(r["basis"] for r in subset)==["X","Z"], "Q22B both bases")
        score = mean(float(r["auroc"]) for r in subset)
        near(score, results["mean_holdout_auroc"][model])
        near(round(score, 4), target)
        scores.append(score)
    diag = document(QTESTS/"Q50_SAME_LINEAGE_EXTERNAL_FLIP_RESULTS.json")["primary"]
    groups = diag["fixed_population_strata"]
    delta = abs(groups["development"]["heading"] - groups["evaluation"]["heading"])
    shortest = min(delta, 1-delta)
    near(shortest, groups["aggregate_heading_separation_turns"])
    near(round(shortest,4), .4817)
    paired = diag["paired_lineages"]
    need(paired["lineages"] == 1120, "Q50 fixed population")
    individual = paired["median_heading_separation_turns"]
    near(round(individual,4), .1903)
    data = document(QTESTS/"Q51_CROSS_ARCHIVE_EXTERNAL_REVERSAL_RESULTS.json")
    summary = data["primary_c2_summary"]
    eligible = [b for n,b in data["branches"].items() if n.endswith(":c2")
                and b["extraction"]["eligible_lineages"] > 0]
    need(summary["strategies"] == 4 and len(eligible) == summary["orientation_reversal_passes"] == 3
         and summary["complete_cycle_passes"] == 0, "Q51 eligible reversals")
    return [("Q22B, mean AUROC", *scores), ("Q50, turns", shortest, individual),
            ("Q51, eligible c2 strategies", len(eligible))]


def lensing():
    """Re-score delay summaries and endpoint ranks, without refitting light curves."""
    pairs = read(LENS/"T459_DELAY_SUMMARY.csv")
    need(len({(r["system"], r["image"]) for r in pairs}) == len(pairs) == 8 and
         len({r["system"] for r in pairs}) == 3, "T459 image pairs")
    improvements, errors, within = [], [], []
    for row in pairs:
        error = abs(float(row["learned_delay_days"])-float(row["published_delay_days"]))
        pct = 100*(1-float(row["holdout_live_dispersion_mag"])/float(row["holdout_zero_dispersion_mag"]))
        near(error, float(row["absolute_error_days"]))
        near(pct, float(row["holdout_improvement_pct"]))
        errors.append(error)
        improvements.append(pct)
        # Apply the quoted uncertainty alone. The protocol permits a separate,
        # explicit resolution allowance. None was added for this editorial count.
        if pct > 0 and error <= float(row["published_sigma_days"]):
            within.append((row["system"][:3], row["image"]))
    better = sum(p > 0 for p in improvements)
    need(better == 7 and sorted(within) == [("HE0","C"),("WFI","C")], "T459 timing")
    near(round(median(improvements),1),13.1)
    near(median(errors),1.5)
    shuffled = read(LENS/"T459_PATH_SHUFFLE_CONTROLS.csv")
    def tails(metric, bound, direction):
        records = [r for r in shuffled if r["split"]=="holdout" and r["metric"] == metric]
        need(len({(r["system"],r["instrument"],r["season"]) for r in records}) == len(records) == 10,
             "T459 season and instrument count")
        return sum(direction*(float(r["observed"])-float(r[bound])) > 0 for r in records)
    area = tails("loop_area_norm","shuffle_q95",1)
    close = tails("return_ratio","shuffle_q05",-1)
    need((area,close) == (5,1), "T459 path geometry")
    return [("T459, better / better and within quoted uncertainty",better,len(within)),
            ("T459, area / endpoint rank", area,close)]


def measurements():
    quantum()
    return {"spring":spring(), "physics":physics(), "breath":breath(), "sky":sky(),
            "reversals":reversals(), "lensing":lensing()}


if __name__=="__main__":
    for topic,table in measurements().items():
        print(topic)
        for row in table:
            print("   ", *(str(v).replace(" × 10⁻¹⁶", "e-16") for v in row))
    print("Physics, timing, spring, orbit, flip and light-curve checks passed.")

