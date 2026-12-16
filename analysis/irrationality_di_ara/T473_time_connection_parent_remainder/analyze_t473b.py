"""T473B: audited parent-scale selection on common causal forecast origins."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import analyze_t473 as base


RESULTS = Path(__file__).resolve().parent / "results"


def common_origin_cv(forecast: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Compare 2x and 4x on identical development source origins."""
    dev = forecast[forecast.split.eq("development")].copy()
    key_cols = ["event_id", "trajectory", "source_index"]
    keys_2 = dev[dev.scale.eq("2x")][key_cols].drop_duplicates()
    keys_4 = dev[dev.scale.eq("4x")][key_cols].drop_duplicates()
    common = keys_2.merge(keys_4, on=key_cols, how="inner")
    dev = dev.merge(common.assign(common_origin=True), on=key_cols, how="inner")

    rows: list[dict] = []
    predictions: list[pd.DataFrame] = []
    for scale in ["2x", "4x"]:
        part = dev[dev.scale.eq(scale)].copy()
        for trajectory in sorted(part.trajectory.unique()):
            train = part[part.trajectory.ne(trajectory)]
            test = part[part.trajectory.eq(trajectory)]
            if train.empty or test.empty:
                continue
            base_model = base.t471.fit_ridge(
                train[base.FEATURE_MAP["clock_parent"]].to_numpy(float),
                train.future_parent_displacement.to_numpy(float), alpha=1.0,
            )
            full_model = base.t471.fit_ridge(
                train[base.FULL_COLS].to_numpy(float),
                train.future_parent_displacement.to_numpy(float), alpha=1.0,
            )
            pred_base = base.t471.predict_ridge(
                base_model, test[base.FEATURE_MAP["clock_parent"]].to_numpy(float)
            )
            pred_full = base.t471.predict_ridge(full_model, test[base.FULL_COLS].to_numpy(float))
            y = test.future_parent_displacement.to_numpy(float)
            rmse_base = float(np.sqrt(np.mean((y - pred_base) ** 2)))
            rmse_full = float(np.sqrt(np.mean((y - pred_full) ** 2)))
            rows.append({
                "scale": scale,
                "trajectory": int(trajectory),
                "rows": int(len(test)),
                "baseline_rmse": rmse_base,
                "full_rmse": rmse_full,
                "normalized_skill": float((rmse_base - rmse_full) / rmse_base) if rmse_base > 0 else np.nan,
            })
            out = test[key_cols + ["target_index", "future_parent_displacement"]].copy()
            out["scale"] = scale
            out["baseline_prediction"] = pred_base
            out["full_prediction"] = pred_full
            predictions.append(out)

    detail = pd.DataFrame(rows)
    pred = pd.concat(predictions, ignore_index=True)
    summaries = []
    for scale in ["2x", "4x"]:
        p = pred[pred.scale.eq(scale)]
        y = p.future_parent_displacement.to_numpy(float)
        rb = float(np.sqrt(np.mean((y - p.baseline_prediction.to_numpy(float)) ** 2)))
        rf = float(np.sqrt(np.mean((y - p.full_prediction.to_numpy(float)) ** 2)))
        summaries.append({
            "scale": scale,
            "trajectory": -1,
            "rows": int(len(p)),
            "trajectories": int(p.trajectory.nunique()),
            "baseline_rmse": rb,
            "full_rmse": rf,
            "normalized_skill": float((rb - rf) / rb) if rb > 0 else np.nan,
        })
    summary = pd.DataFrame(summaries).sort_values(
        ["normalized_skill", "full_rmse", "scale"], ascending=[False, True, True]
    )
    return pd.concat([detail, pd.DataFrame(summaries)], ignore_index=True, sort=False), pred, summary


def main() -> None:
    frames = base.t471.load_bosch()
    events = base.t471.eligible_events(frames)
    inherited_reference = base.t471.add_reference_and_ara(frames, events)
    base.t472.add_directional_coordinates(frames)
    ridge_reference = base.add_expected_parent_ridge(frames)
    initial_paths = base.event_paths(frames, events)
    wavelength_rows, wavelength = base.estimate_wavelengths(initial_paths, events)

    scale_meta = {}
    for label, item in wavelength["candidate_windows"].items():
        scale_meta[label] = base.add_parent_scale_features(frames, label, int(item["samples"]))
        for df in frames.values():
            df[f"history_s_{label}"] = float(item["seconds"])
    paths = base.event_paths(frames, events)

    collapse_normal = np.concatenate([
        frames[i].loc[~frames[i].cutoff_active, "parent_displacement"].to_numpy(float)
        for i in sorted(base.t471.DEV_IDS)
    ])
    collapse_threshold = float(np.nanquantile(collapse_normal, 0.95))

    candidate_forecast = pd.concat([
        base.build_forecast_rows(
            paths, events, label, int(item["multiplier"]), int(item["samples"]),
            int(item["samples"]), "scale", collapse_threshold,
        )
        for label, item in wavelength["candidate_windows"].items()
    ], ignore_index=True)

    cv, cv_predictions, cv_summary = common_origin_cv(candidate_forecast)
    selected_scale = str(cv_summary.iloc[0].scale)
    alternate_scale = "4x" if selected_scale == "2x" else "2x"

    selected_item = wavelength["candidate_windows"][selected_scale]
    diagnostic_frames = [
        base.build_forecast_rows(
            paths, events, selected_scale, int(selected_item["multiplier"]),
            int(selected_item["samples"]), horizon_samples, "clock", collapse_threshold,
        )
        for horizon_samples in [5, 10, 20, 30, 50]
    ]
    all_forecast = pd.concat([candidate_forecast, *diagnostic_frames], ignore_index=True)
    metrics, predictions, reg_models, _ = base.fit_forecast_ladder(all_forecast)

    boot = base.bootstrap_improvements(predictions, selected_scale)
    boot_summary = base.bootstrap_summary(boot)
    shift = base.shift_time_history_null(all_forecast, selected_scale, reg_models, predictions)
    shift_observed = float(shift.loc[shift.replicate.eq(0), "gain_over_connection"].iloc[0])
    shift_null = shift.loc[shift.replicate.ne(0), "gain_over_connection"].to_numpy(float)
    shift_p = float((1 + np.sum(shift_null >= shift_observed)) / (len(shift_null) + 1))
    calibration = base.calibration_bins(predictions, selected_scale)
    gains = base.trajectory_gains(predictions, selected_scale)
    landmarks = base.event_landmarks(frames, events, collapse_threshold)
    reversal = base.t472.reversal_checks(paths)
    phase = base.phase_envelopes(paths, events, ["2x", "4x"])
    example_state, example_forecast, example_id = base.selected_example(paths, events, predictions, selected_scale)

    selected_metrics = metrics[
        metrics.horizon_kind.eq("scale")
        & metrics.scale.eq(selected_scale)
        & metrics.population.eq("holdout")
    ].set_index("model")
    better_single = min(["connection", "time_history"], key=lambda x: float(selected_metrics.loc[x, "rmse"]))
    best_single_boot = boot_summary.set_index("comparator").loc[better_single]
    rem_boot = boot_summary.set_index("comparator").loc["joint_no_remainder"]
    full_rmse = float(selected_metrics.loc["joint_remainder", "rmse"])
    supported = bool(
        full_rmse < float(selected_metrics.loc["clock_parent", "rmse"])
        and full_rmse < float(selected_metrics.loc["connection", "rmse"])
        and full_rmse < float(selected_metrics.loc["time_history", "rmse"])
        and float(best_single_boot.ci_low) > 0
        and float(selected_metrics.loc["joint_remainder", "brier"]) < float(selected_metrics.loc["clock_parent", "brier"])
        and shift_p <= 0.05
    )
    remainder_supported = bool(float(rem_boot.observed) > 0 and float(rem_boot.ci_low) > 0)

    result = {
        "test": "T473B_time_connection_parent_remainder",
        "status": "joint_prediction_supported" if supported else "joint_prediction_not_supported",
        "claim_boundary": "Forecasts the measured combustion–exhaust parent response, not external fuel commands, torque, whole-engine failure, death or universal Time.",
        "method_audit": "T473A raw-RMSE scale selection superseded by common-origin normalized skill.",
        "source": {
            "trajectories": len(frames),
            "development_trajectories": len(base.t471.DEV_IDS),
            "holdout_trajectories": len(base.t471.HOLDOUT_IDS),
            "eligible_events": int(len(events)),
            "development_events": int(events.split.eq("development").sum()),
            "holdout_events": int(events.split.eq("holdout").sum()),
            "sample_interval_s": base.DT,
        },
        "wavelength": wavelength,
        "selected_scale": selected_scale,
        "alternate_scale": alternate_scale,
        "selection": json.loads(cv_summary.to_json(orient="records")),
        "common_origin_rows_per_scale": int(cv_summary.iloc[0].rows),
        "collapse_threshold": collapse_threshold,
        "ridge_reference": ridge_reference,
        "scale_meta": scale_meta,
        "inherited_reference": inherited_reference,
        "selected_holdout_metrics": json.loads(selected_metrics.reset_index().to_json(orient="records")),
        "better_single_side": better_single,
        "best_single_bootstrap": {k: float(v) if isinstance(v, (float, np.floating)) else v for k, v in best_single_boot.to_dict().items()},
        "remainder_bootstrap": {k: float(v) if isinstance(v, (float, np.floating)) else v for k, v in rem_boot.to_dict().items()},
        "shift_alignment": {"observed_gain_over_connection": shift_observed, "p": shift_p, "replicates": int(len(shift_null))},
        "supported": supported,
        "remainder_supported": remainder_supported,
        "example_event": example_id,
        "reversal": {
            "max_swap_error": float(reversal.swap_error.max()),
            "max_beta_sign_error": float(reversal.beta_sign_error.max()),
        },
    }

    base.write_csv(events, "T473B_EVENTS.csv")
    base.write_csv(wavelength_rows, "T473B_WAVELENGTH.csv")
    base.write_csv(cv, "T473B_SCALE_SELECTION_CV.csv")
    base.write_csv(cv_predictions, "T473B_SCALE_SELECTION_PREDICTIONS.csv")
    base.write_csv(metrics, "T473B_MODEL_METRICS.csv")
    selected_rows = all_forecast[
        all_forecast.horizon_kind.eq("scale") & all_forecast.scale.eq(selected_scale)
    ].copy()
    selected_predictions = predictions[
        predictions.horizon_kind.eq("scale") & predictions.scale.eq(selected_scale)
    ].copy()
    base.write_csv(selected_rows, "T473B_SELECTED_SCALE_FORECAST_ROWS.csv")
    base.write_csv(selected_predictions, "T473B_SELECTED_SCALE_PREDICTIONS.csv")
    base.write_csv(boot, "T473B_BOOTSTRAP.csv")
    base.write_csv(boot_summary, "T473B_BOOTSTRAP_SUMMARY.csv")
    base.write_csv(shift, "T473B_SHIFT_NULL.csv")
    base.write_csv(calibration, "T473B_CALIBRATION.csv")
    base.write_csv(gains, "T473B_TRAJECTORY_GAINS.csv")
    base.write_csv(landmarks, "T473B_EVENT_LANDMARKS.csv")
    base.write_csv(reversal, "T473B_REVERSAL.csv")
    base.write_csv(phase, "T473B_PHASE_ENVELOPE.csv")
    base.write_csv(example_state, "T473B_EXAMPLE_STATE.csv")
    base.write_csv(example_forecast, "T473B_EXAMPLE_FORECAST.csv")
    (RESULTS / "T473B_RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "child_wavelength_s": wavelength["child_wavelength_s"],
        "selected_scale": selected_scale,
        "selected_horizon_s": wavelength["candidate_windows"][selected_scale]["seconds"],
        "scale_skill": json.loads(cv_summary.to_json(orient="records")),
        "remainder_supported": remainder_supported,
        "example_event": example_id,
    }, indent=2))


if __name__ == "__main__":
    main()

