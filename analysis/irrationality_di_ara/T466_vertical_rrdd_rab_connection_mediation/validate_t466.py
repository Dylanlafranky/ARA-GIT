from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def record(checks, name, passed, evidence, severity="high"):
    checks.append({
        "check": name,
        "passed": bool(passed),
        "evidence": evidence,
        "severity": severity,
    })


def independent_path_excess(x, y):
    points = np.column_stack([x, y]).astype(float)
    steps = np.linalg.norm(np.diff(points, axis=0), axis=1)
    path = np.r_[0.0, np.cumsum(steps)]
    displacement = np.linalg.norm(points - points[0], axis=1)
    return path - displacement


def metric_values(actual, predicted):
    residual = actual - predicted
    mae = float(np.mean(np.abs(residual)))
    rmse = float(np.sqrt(np.mean(residual**2)))
    denominator = float(np.sum((actual - np.mean(actual)) ** 2))
    r2 = float(1 - np.sum(residual**2) / denominator) if denominator else np.nan
    sign_accuracy = float(np.mean(np.sign(predicted) == np.sign(actual)))
    return mae, rmse, r2, sign_accuracy


def main():
    checks = []
    source = json.loads((RESULTS / "T466_SOURCE_PROFILE.json").read_text(encoding="utf-8"))
    raw = pd.read_csv(RESULTS / "T466_CYCLE_TABLE_RAW.csv")
    points = pd.read_csv(RESULTS / "T466_ENGINEERED_POINTS.csv")
    eligible = pd.read_csv(RESULTS / "T466_ELIGIBLE_FORECAST_ROWS.csv")
    model_metrics = pd.read_csv(RESULTS / "T466_MODEL_METRICS.csv")
    predictions = pd.read_csv(RESULTS / "T466_HOLDOUT_PREDICTIONS.csv")
    mediation = pd.read_csv(RESULTS / "T466_MEDIATION_CHECKS.csv")
    chronology = pd.read_csv(RESULTS / "T466_CHRONOLOGY_SUMMARY.csv")
    nulls = pd.read_csv(RESULTS / "T466_CHRONOLOGY_NULL.csv")
    sensitivity = pd.read_csv(RESULTS / "T466_RAB_WINDOW_SENSITIVITY.csv")
    events = pd.read_csv(RESULTS / "T466_EVENTS.csv")

    record(
        checks,
        "NASA archive resolves to 34 unique cells",
        source["unique_battery_count"] == 34,
        {"mat_files": source["mat_file_count"], "unique_batteries": source["unique_battery_count"]},
    )
    record(
        checks,
        "Duplicate ids are limited to the documented B0025-B0028 copies",
        set(source["duplicate_battery_ids"]) == {"B0025", "B0026", "B0027", "B0028"},
        sorted(source["duplicate_battery_ids"]),
    )

    primary = raw[raw["battery_id"].isin(["B0005", "B0006", "B0007", "B0018"])]
    coverage = primary.groupby("battery_id").agg(
        rows=("capacity_ah", "size"),
        charge=("charge_wh", "count"),
        impedance=("rct_ohm", "count"),
        zero_capacity=("capacity_ah", lambda x: int((x <= 0).sum())),
    )
    record(
        checks,
        "Primary cohort has complete charge pairing and no zero capacities",
        bool((coverage["rows"] == coverage["charge"]).all() and (coverage["zero_capacity"] == 0).all()),
        coverage.reset_index().to_dict("records"),
    )
    record(
        checks,
        "Impedance links are causal, never future-dated",
        bool((eligible["impedance_age_operations"] >= 1).all() and (eligible["impedance_age_hours"] >= 0).all()),
        {
            "min_age_operations": float(eligible["impedance_age_operations"].min()),
            "max_age_operations": float(eligible["impedance_age_operations"].max()),
            "max_age_hours": float(eligible["impedance_age_hours"].max()),
        },
    )

    max_sum_error = float(np.nanmax(np.abs(points["g_rr_ara"] + points["g_dd_ara"] - 2)))
    record(
        checks,
        "Grandchild energy coordinates close to 2 by definition",
        max_sum_error < 1e-10,
        {"max_absolute_error": max_sum_error, "interpretation": "coordinate check, not evidence"},
    )
    record(
        checks,
        "Vertical R_AB is nonnegative",
        bool(points["rab_cumulative"].dropna().min() >= -1e-10 and points["rab_local8"].dropna().min() >= -1e-10),
        {
            "cumulative_min": float(points["rab_cumulative"].min()),
            "local8_min": float(points["rab_local8"].min()),
        },
    )

    sample = points[points["battery_id"] == "B0007"].sort_values("discharge_index").head(80)
    recomputed = independent_path_excess(sample["g_dd_ara"].to_numpy(), sample["parent_degradation_ara"].to_numpy())
    rab_error = float(np.max(np.abs(recomputed - sample["rab_cumulative"].to_numpy())))
    record(
        checks,
        "Independent cumulative R_AB recomputation matches",
        rab_error < 1e-10,
        {"battery": "B0007", "rows": len(sample), "max_absolute_error": rab_error},
    )

    target_errors = []
    for battery_id, group in points.groupby("battery_id"):
        group = group.sort_values("discharge_index")
        expected = group["capacity_ah"] - group["capacity_ah"].shift(-5)
        observed = group["parent_loss_next5"]
        mask = expected.notna() & observed.notna()
        target_errors.append(float(np.max(np.abs(expected[mask] - observed[mask]))))
    record(
        checks,
        "Five-cycle parent target is aligned without look-ahead in features",
        max(target_errors) < 1e-12,
        {"max_target_error": max(target_errors), "feature_rows_begin_at_cycle": int(eligible.discharge_index.min())},
    )
    record(
        checks,
        "Frozen physical-cell split is preserved",
        set(eligible[eligible.battery_id.isin(["B0005", "B0006"])].battery_id) == {"B0005", "B0006"}
        and set(eligible[eligible.battery_id.isin(["B0007", "B0018"])].battery_id) == {"B0007", "B0018"},
        {
            "development_rows": int(eligible.battery_id.isin(["B0005", "B0006"]).sum()),
            "holdout_rows": int(eligible.battery_id.isin(["B0007", "B0018"]).sum()),
        },
    )

    recomputation_errors = []
    for model_name, group in predictions.groupby("model"):
        actual = group["actual_parent_loss_next5"].to_numpy()
        predicted = group["predicted_parent_loss_next5"].to_numpy()
        recomputed_metrics = metric_values(actual, predicted)
        saved = model_metrics[(model_metrics.model == model_name) & (model_metrics.battery_id == "POOLED")].iloc[0]
        recomputation_errors.extend([
            abs(recomputed_metrics[0] - saved.mae),
            abs(recomputed_metrics[1] - saved.rmse),
            abs(recomputed_metrics[2] - saved.r2),
            abs(recomputed_metrics[3] - saved.sign_accuracy),
        ])
    record(
        checks,
        "Independent model metric recomputation matches saved values",
        max(recomputation_errors) < 1e-12,
        {"max_absolute_error": max(recomputation_errors), "models": int(predictions.model.nunique())},
    )

    pooled = model_metrics[model_metrics.battery_id == "POOLED"].set_index("model")
    combined_mae = float(pooled.loc["Combined", "mae"])
    state_mae = float(pooled.loc["State/clock baseline", "mae"])
    mean_mae = float(pooled.loc["Development-mean reference", "mae"])
    record(
        checks,
        "Combined cut improves over state/clock regression",
        combined_mae < state_mae,
        {"combined_mae_ah": combined_mae, "state_clock_mae_ah": state_mae, "relative_gain": 1 - combined_mae / state_mae},
        severity="medium",
    )
    record(
        checks,
        "Combined cut beats simple development-mean reference",
        combined_mae < mean_mae,
        {"combined_mae_ah": combined_mae, "development_mean_mae_ah": mean_mae, "relative_gain": 1 - combined_mae / mean_mae},
        severity="critical",
    )

    med = mediation.set_index("check")
    connection_link = float(med.loc["Connection change: + grandchild", "mae"]) < float(med.loc["Connection change: baseline", "mae"])
    parent_connection_gain = float(med.loc["Parent loss: baseline + grandchild + connection", "mae_gain_from_prior_row"])
    parent_history_gain = float(med.loc["Parent loss: full vertical cut", "mae_gain_from_prior_row"])
    record(
        checks,
        "Grandchild state predicts later connection change",
        connection_link,
        {
            "baseline_mae": float(med.loc["Connection change: baseline", "mae"]),
            "grandchild_mae": float(med.loc["Connection change: + grandchild", "mae"]),
        },
        severity="high",
    )
    record(
        checks,
        "Connection child improves parent forecast after grandchild state",
        parent_connection_gain > 0,
        {"relative_mae_gain": parent_connection_gain},
    )
    record(
        checks,
        "Vertical history improves after grandchild and connection child",
        parent_history_gain > 0,
        {"relative_mae_gain": parent_history_gain},
    )

    for control_name in [
        "history-only circular shift",
        "grandchild+connection+history circular shift",
    ]:
        row = chronology[chronology.control == control_name].iloc[0]
        record(
            checks,
            f"Chronology beats {control_name}",
            float(row.empirical_p_actual_better) < 0.05,
            {
                "actual_mae": float(row.actual_mae),
                "control_median_mae": float(row.control_median_mae),
                "empirical_p": float(row.empirical_p_actual_better),
                "null_iterations": int((nulls.null_type == control_name).sum()),
            },
        )
    reverse = chronology[chronology.control == "reverse-history R_AB"].iloc[0]
    record(
        checks,
        "Forward history beats reverse-history descriptive control",
        float(reverse.actual_mae) < float(reverse.control_median_mae),
        {"forward_mae": float(reverse.actual_mae), "reverse_mae": float(reverse.control_median_mae)},
        severity="medium",
    )
    record(
        checks,
        "Frozen local-8 R_AB is best of 4/8/16 sensitivity windows",
        int(sensitivity.loc[sensitivity.mae.idxmin(), "window"]) == 8,
        sensitivity.to_dict("records"),
        severity="medium",
    )

    observed_crossings = int((events.event_type == "observed EOL crossing").sum())
    record(
        checks,
        "Event inventory preserves three crossings and one censored cell",
        observed_crossings == 3 and len(events) == 4,
        events.to_dict("records"),
    )

    critical_failures = [item for item in checks if item["severity"] == "critical" and not item["passed"]]
    high_failures = [item for item in checks if item["severity"] == "high" and not item["passed"]]
    payload = {
        "overall_assessment": "Share with caveats" if not critical_failures else "Needs revision for predictive claim; geometry may be reported",
        "checks_total": len(checks),
        "checks_passed": sum(item["passed"] for item in checks),
        "critical_failures": len(critical_failures),
        "high_failures": len(high_failures),
        "checks": checks,
        "required_caveats": [
            "The combined model does not beat the development-mean forecast reference.",
            "The grandchild state does not improve prediction of later impedance change, so the proposed G -> C_Q mediation chain is incomplete.",
            "Chronological ordering is detectable relative to shifts, but this does not rescue out-of-sample calibration.",
            "There are four physical cells; repeated cycle rows are not independent subjects.",
            "Repair is not independently observed, so this is an RRDD-shaped partial cut.",
        ],
    }
    (RESULTS / "T466_VALIDATION.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
