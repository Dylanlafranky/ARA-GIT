from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
RAW = RESULTS / "T466_CYCLE_TABLE_RAW.csv"
DEV_CELLS = ["B0005", "B0006"]
HOLDOUT_CELLS = ["B0007", "B0018"]
HORIZON = 5
RIDGE_ALPHA = 1.0
RNG_SEED = 466


def json_clean(value):
    if isinstance(value, dict):
        return {key: json_clean(item) for key, item in value.items()}
    if isinstance(value, list):
        return [json_clean(item) for item in value]
    if isinstance(value, (float, np.floating)) and not np.isfinite(value):
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    return value


BASE_FEATURES = [
    "capacity_ah",
    "discharge_index",
    "elapsed_days",
    "discharge_min_voltage_v",
    "discharge_mean_abs_current_a",
    "impedance_age_operations",
    "impedance_age_hours",
]
GRANDCHILD_FEATURES = [
    "g_rr_ara",
    "g_dd_ara",
    "charge_wh",
    "discharge_wh",
    "energy_efficiency",
    "thermal_norm",
]
CONNECTION_FEATURES = [
    "log_re",
    "log_rct",
    "re_change_1",
    "rct_change_1",
]
HISTORY_FEATURES = [
    "rab_cumulative",
    "rab_local8",
    "throughput_wh",
]


def path_excess(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    points = np.column_stack([x, y]).astype(float)
    out = np.full(len(points), np.nan)
    valid = np.isfinite(points).all(axis=1)
    valid_indices = np.flatnonzero(valid)
    if len(valid_indices) == 0:
        return out
    valid_points = points[valid]
    steps = np.linalg.norm(np.diff(valid_points, axis=0), axis=1)
    path = np.r_[0.0, np.cumsum(steps)]
    displacement = np.linalg.norm(valid_points - valid_points[0], axis=1)
    out[valid_indices] = path - displacement
    return out


def local_path_excess(x: np.ndarray, y: np.ndarray, window: int) -> np.ndarray:
    points = np.column_stack([x, y]).astype(float)
    out = np.full(len(points), np.nan)
    for end in range(len(points)):
        start = max(0, end - window + 1)
        block = points[start : end + 1]
        block = block[np.isfinite(block).all(axis=1)]
        if len(block) < 2:
            out[end] = 0.0 if len(block) == 1 else np.nan
            continue
        path = np.linalg.norm(np.diff(block, axis=0), axis=1).sum()
        displacement = np.linalg.norm(block[-1] - block[0])
        out[end] = path - displacement
    return out


def reverse_history(values_x: np.ndarray, values_y: np.ndarray, window: int):
    x_rev = values_x[::-1]
    y_rev = values_y[::-1]
    cumulative = path_excess(x_rev, y_rev)[::-1]
    local = local_path_excess(x_rev, y_rev, window)[::-1]
    return cumulative, local


@dataclass
class RobustRidge:
    features: list[str]
    alpha: float = RIDGE_ALPHA
    low: np.ndarray | None = None
    high: np.ndarray | None = None
    median: np.ndarray | None = None
    iqr: np.ndarray | None = None
    beta: np.ndarray | None = None
    y_mean: float = 0.0

    def _matrix(self, frame: pd.DataFrame, fit: bool) -> np.ndarray:
        matrix = frame[self.features].to_numpy(dtype=float)
        if fit:
            self.low = np.nanquantile(matrix, 0.01, axis=0)
            self.high = np.nanquantile(matrix, 0.99, axis=0)
            self.median = np.nanmedian(matrix, axis=0)
            q25 = np.nanquantile(matrix, 0.25, axis=0)
            q75 = np.nanquantile(matrix, 0.75, axis=0)
            self.iqr = q75 - q25
            self.iqr[~np.isfinite(self.iqr) | (self.iqr < 1e-12)] = 1.0
        matrix = np.where(np.isfinite(matrix), matrix, self.median)
        matrix = np.clip(matrix, self.low, self.high)
        return (matrix - self.median) / self.iqr

    def fit(self, frame: pd.DataFrame, target: str):
        x = self._matrix(frame, fit=True)
        y = frame[target].to_numpy(dtype=float)
        self.y_mean = float(np.mean(y))
        centered = y - self.y_mean
        regularized = x.T @ x + self.alpha * np.eye(x.shape[1])
        self.beta = np.linalg.solve(regularized, x.T @ centered)
        return self

    def predict(self, frame: pd.DataFrame) -> np.ndarray:
        x = self._matrix(frame, fit=False)
        return self.y_mean + x @ self.beta

    def coefficient_rows(self, model_name: str):
        return [
            {
                "model": model_name,
                "feature": feature,
                "standardized_coefficient": float(coefficient),
            }
            for feature, coefficient in zip(self.features, self.beta)
        ]


def metrics(y: np.ndarray, pred: np.ndarray):
    residual = y - pred
    mae = float(np.mean(np.abs(residual)))
    rmse = float(np.sqrt(np.mean(residual**2)))
    denominator = float(np.sum((y - np.mean(y)) ** 2))
    r2 = float(1 - np.sum(residual**2) / denominator) if denominator > 0 else np.nan
    sign_accuracy = float(np.mean(np.sign(pred) == np.sign(y)))
    return {"mae": mae, "rmse": rmse, "r2": r2, "sign_accuracy": sign_accuracy}


def build_coordinates(frame: pd.DataFrame):
    frame = frame.copy()
    frame["energy_efficiency"] = frame["discharge_wh"] / frame["charge_wh"]
    energy_total = frame["charge_wh"] + frame["discharge_wh"]
    frame["g_rr_ara"] = 2 * frame["charge_wh"] / energy_total
    frame["g_dd_ara"] = 2 * frame["discharge_wh"] / energy_total
    frame["r_total_ohm"] = frame["re_ohm"] + frame["rct_ohm"]
    frame["log_re"] = np.log(frame["re_ohm"].where(frame["re_ohm"] > 0))
    frame["log_rct"] = np.log(frame["rct_ohm"].where(frame["rct_ohm"] > 0))
    frame["log_rtotal"] = np.log(frame["r_total_ohm"].where(frame["r_total_ohm"] > 0))

    built = []
    for battery_id, group in frame.groupby("battery_id", sort=False):
        group = group.sort_values("discharge_index").copy()
        initial = group.head(10)
        c0 = float(initial["capacity_ah"].median())
        thermal0 = float(initial["discharge_temperature_excess_c_s"].median())
        resistance0 = float(group["r_total_ohm"].dropna().head(10).median())
        group["capacity_initial_ah"] = c0
        group["parent_degradation_ara"] = np.clip(
            2 * (c0 - group["capacity_ah"]) / (c0 - 1.4), 0, 2
        )
        group["thermal_norm"] = group["discharge_temperature_excess_c_s"] / thermal0
        group["resistance_relative_change"] = group["r_total_ohm"] / resistance0 - 1
        group["throughput_wh"] = group["discharge_wh"].fillna(0).cumsum()
        group["rab_cumulative"] = path_excess(
            group["g_dd_ara"].to_numpy(), group["parent_degradation_ara"].to_numpy()
        )
        for window in (4, 8, 16):
            group[f"rab_local{window}"] = local_path_excess(
                group["g_dd_ara"].to_numpy(),
                group["parent_degradation_ara"].to_numpy(),
                window,
            )
        reverse_cum, reverse_local = reverse_history(
            group["g_dd_ara"].to_numpy(),
            group["parent_degradation_ara"].to_numpy(),
            8,
        )
        group["rab_cumulative_reverse"] = reverse_cum
        group["rab_local8_reverse"] = reverse_local
        group["parent_loss_next5"] = group["capacity_ah"] - group["capacity_ah"].shift(-HORIZON)
        group["connection_change_next5"] = group["log_rtotal"].shift(-HORIZON) - group["log_rtotal"]
        built.append(group)

    frame = pd.concat(built, ignore_index=True)

    dev = frame[frame["battery_id"].isin(DEV_CELLS)]
    eol_changes = []
    for _, group in dev.groupby("battery_id"):
        crossing = group[group["capacity_ah"] <= 1.4]
        if len(crossing):
            eol_changes.append(float(crossing.iloc[0]["resistance_relative_change"]))
    resistance_scale = float(np.nanmedian(eol_changes)) if eol_changes else np.nan
    if not np.isfinite(resistance_scale) or resistance_scale <= 0:
        resistance_scale = float(np.nanquantile(dev["resistance_relative_change"], 0.95))
    frame["connection_damage_ara"] = np.clip(
        2 * frame["resistance_relative_change"] / resistance_scale, 0, 2
    )
    rab_scale = float(np.nanquantile(dev["rab_local8"], 0.95))
    frame["rab_local8_display"] = np.clip(2 * frame["rab_local8"] / rab_scale, 0, 2)
    return frame, resistance_scale, rab_scale


def eligible_rows(frame: pd.DataFrame):
    required = [
        "capacity_ah", "charge_wh", "discharge_wh", "re_ohm", "rct_ohm",
        "parent_loss_next5", "g_dd_ara", "rab_local8",
    ]
    mask = frame["discharge_index"].ge(9)
    for column in required:
        mask &= np.isfinite(frame[column])
    return frame[mask].copy()


def score_model_ladder(dev: pd.DataFrame, holdout: pd.DataFrame):
    feature_sets = {
        "State/clock baseline": BASE_FEATURES,
        "+ Grandchild state": BASE_FEATURES + GRANDCHILD_FEATURES,
        "+ Connection child": BASE_FEATURES + CONNECTION_FEATURES,
        "+ Vertical history": BASE_FEATURES + HISTORY_FEATURES,
        "Combined": BASE_FEATURES + GRANDCHILD_FEATURES + CONNECTION_FEATURES + HISTORY_FEATURES,
    }
    model_rows = []
    prediction_rows = []
    coefficient_rows = []
    models = {}
    y_holdout = holdout["parent_loss_next5"].to_numpy(dtype=float)

    reference_predictions = {
        "Zero-change reference": np.zeros(len(holdout)),
        "Development-mean reference": np.full(len(holdout), float(dev["parent_loss_next5"].mean())),
    }
    for model_name, pred in reference_predictions.items():
        pooled = metrics(y_holdout, pred)
        model_rows.append({"model": model_name, "battery_id": "POOLED", "rows": len(holdout), **pooled})
        for battery_id, group in holdout.assign(prediction=pred).groupby("battery_id"):
            result = metrics(group["parent_loss_next5"].to_numpy(), group["prediction"].to_numpy())
            model_rows.append({"model": model_name, "battery_id": battery_id, "rows": len(group), **result})
        for index, value in zip(holdout.index, pred):
            prediction_rows.append({
                "model": model_name,
                "battery_id": holdout.loc[index, "battery_id"],
                "discharge_index": int(holdout.loc[index, "discharge_index"]),
                "actual_parent_loss_next5": float(holdout.loc[index, "parent_loss_next5"]),
                "predicted_parent_loss_next5": float(value),
            })

    for model_name, features in feature_sets.items():
        model = RobustRidge(features).fit(dev, "parent_loss_next5")
        models[model_name] = model
        pred = model.predict(holdout)
        pooled = metrics(y_holdout, pred)
        model_rows.append({"model": model_name, "battery_id": "POOLED", "rows": len(holdout), **pooled})
        for battery_id, group in holdout.assign(prediction=pred).groupby("battery_id"):
            result = metrics(group["parent_loss_next5"].to_numpy(), group["prediction"].to_numpy())
            model_rows.append({"model": model_name, "battery_id": battery_id, "rows": len(group), **result})
        for index, value in zip(holdout.index, pred):
            prediction_rows.append({
                "model": model_name,
                "battery_id": holdout.loc[index, "battery_id"],
                "discharge_index": int(holdout.loc[index, "discharge_index"]),
                "actual_parent_loss_next5": float(holdout.loc[index, "parent_loss_next5"]),
                "predicted_parent_loss_next5": float(value),
            })
        coefficient_rows.extend(model.coefficient_rows(model_name))

    metrics_frame = pd.DataFrame(model_rows)
    baseline_mae = float(metrics_frame.query("model == 'State/clock baseline' and battery_id == 'POOLED'")["mae"].iloc[0])
    development_mean_mae = float(metrics_frame.query("model == 'Development-mean reference' and battery_id == 'POOLED'")["mae"].iloc[0])
    metrics_frame["mae_improvement_vs_baseline"] = np.where(
        metrics_frame["battery_id"].eq("POOLED"),
        1 - metrics_frame["mae"] / baseline_mae,
        np.nan,
    )
    metrics_frame["mae_improvement_vs_development_mean"] = np.where(
        metrics_frame["battery_id"].eq("POOLED"),
        1 - metrics_frame["mae"] / development_mean_mae,
        np.nan,
    )
    return metrics_frame, pd.DataFrame(prediction_rows), pd.DataFrame(coefficient_rows), models


def mediation_checks(dev: pd.DataFrame, holdout: pd.DataFrame):
    available_dev = dev[np.isfinite(dev["connection_change_next5"])].copy()
    available_holdout = holdout[np.isfinite(holdout["connection_change_next5"])].copy()
    rows = []
    connection_models = {
        "Connection change: baseline": BASE_FEATURES,
        "Connection change: + grandchild": BASE_FEATURES + GRANDCHILD_FEATURES,
    }
    for name, features in connection_models.items():
        model = RobustRidge(features).fit(available_dev, "connection_change_next5")
        pred = model.predict(available_holdout)
        rows.append({
            "check": name,
            "target": "five-cycle log total-resistance change",
            "rows": len(available_holdout),
            **metrics(available_holdout["connection_change_next5"].to_numpy(), pred),
        })

    parent_models = {
        "Parent loss: baseline + grandchild": BASE_FEATURES + GRANDCHILD_FEATURES,
        "Parent loss: baseline + grandchild + connection": BASE_FEATURES + GRANDCHILD_FEATURES + CONNECTION_FEATURES,
        "Parent loss: full vertical cut": BASE_FEATURES + GRANDCHILD_FEATURES + CONNECTION_FEATURES + HISTORY_FEATURES,
    }
    for name, features in parent_models.items():
        model = RobustRidge(features).fit(dev, "parent_loss_next5")
        pred = model.predict(holdout)
        rows.append({
            "check": name,
            "target": "five-cycle parent capacity loss",
            "rows": len(holdout),
            **metrics(holdout["parent_loss_next5"].to_numpy(), pred),
        })
    result = pd.DataFrame(rows)
    result["mae_gain_from_prior_row"] = np.nan
    for target, indices in result.groupby("target").groups.items():
        ordered = list(indices)
        for previous, current in zip(ordered, ordered[1:]):
            result.loc[current, "mae_gain_from_prior_row"] = 1 - result.loc[current, "mae"] / result.loc[previous, "mae"]
    return result


def chronology_controls(holdout: pd.DataFrame, combined: RobustRidge):
    rng = np.random.default_rng(RNG_SEED)
    y = holdout["parent_loss_next5"].to_numpy(dtype=float)
    actual_mae = metrics(y, combined.predict(holdout))["mae"]
    history_columns = HISTORY_FEATURES
    whole_block = GRANDCHILD_FEATURES + CONNECTION_FEATURES + HISTORY_FEATURES
    rows = []

    for null_type, columns in [
        ("history-only circular shift", history_columns),
        ("grandchild+connection+history circular shift", whole_block),
    ]:
        for iteration in range(1000):
            shifted = holdout.copy()
            for _, indices in shifted.groupby("battery_id").groups.items():
                indices = np.asarray(list(indices))
                if len(indices) < 2:
                    continue
                offset = int(rng.integers(1, len(indices)))
                shifted.loc[indices, columns] = np.roll(
                    holdout.loc[indices, columns].to_numpy(), offset, axis=0
                )
            null_mae = metrics(y, combined.predict(shifted))["mae"]
            rows.append({"null_type": null_type, "iteration": iteration, "mae": null_mae})

    reverse = holdout.copy()
    reverse["rab_cumulative"] = reverse["rab_cumulative_reverse"]
    reverse["rab_local8"] = reverse["rab_local8_reverse"]
    reverse_mae = metrics(y, combined.predict(reverse))["mae"]
    summary = []
    nulls = pd.DataFrame(rows)
    for null_type, group in nulls.groupby("null_type"):
        p_value = float((1 + np.sum(group["mae"] <= actual_mae)) / (1 + len(group)))
        summary.append({
            "control": null_type,
            "actual_mae": actual_mae,
            "control_median_mae": float(group["mae"].median()),
            "control_p05_mae": float(group["mae"].quantile(0.05)),
            "control_p95_mae": float(group["mae"].quantile(0.95)),
            "empirical_p_actual_better": p_value,
            "actual_better_than_control_median": bool(actual_mae < float(group["mae"].median())),
        })
    summary.append({
        "control": "reverse-history R_AB",
        "actual_mae": actual_mae,
        "control_median_mae": reverse_mae,
        "control_p05_mae": reverse_mae,
        "control_p95_mae": reverse_mae,
        "empirical_p_actual_better": np.nan,
        "actual_better_than_control_median": bool(actual_mae < reverse_mae),
    })
    return nulls, pd.DataFrame(summary)


def rab_window_sensitivity(dev: pd.DataFrame, holdout: pd.DataFrame):
    rows = []
    for window in (4, 8, 16):
        features = BASE_FEATURES + ["rab_cumulative", f"rab_local{window}", "throughput_wh"]
        model = RobustRidge(features).fit(dev, "parent_loss_next5")
        pred = model.predict(holdout)
        rows.append({"window": window, **metrics(holdout["parent_loss_next5"].to_numpy(), pred)})
    return pd.DataFrame(rows)


def event_windows(frame: pd.DataFrame):
    rows = []
    event_summary = []
    for battery_id, group in frame.groupby("battery_id"):
        group = group.sort_values("discharge_index")
        crossing = group[group["capacity_ah"] <= 1.4]
        if len(crossing):
            event_index = int(crossing.iloc[0]["discharge_index"])
            event_type = "observed EOL crossing"
        else:
            event_index = int(group.iloc[-1]["discharge_index"])
            event_type = "right-censored near-EOL endpoint"
        event_summary.append({
            "battery_id": battery_id,
            "event_index": event_index,
            "event_type": event_type,
            "capacity_at_event_ah": float(group.loc[group["discharge_index"] == event_index, "capacity_ah"].iloc[0]),
        })
        block = group[(group["discharge_index"] >= event_index - 20) & (group["discharge_index"] <= event_index + 10)].copy()
        block["event_offset"] = block["discharge_index"] - event_index
        block["event_type"] = event_type
        rows.append(block)
    return pd.concat(rows, ignore_index=True), pd.DataFrame(event_summary)


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    raw = pd.read_csv(RAW)
    primary = raw[raw["battery_id"].isin(DEV_CELLS + HOLDOUT_CELLS)].copy()
    engineered, resistance_scale, rab_scale = build_coordinates(primary)
    eligible = eligible_rows(engineered)
    dev = eligible[eligible["battery_id"].isin(DEV_CELLS)].copy()
    holdout = eligible[eligible["battery_id"].isin(HOLDOUT_CELLS)].copy()

    model_metrics, predictions, coefficients, models = score_model_ladder(dev, holdout)
    mediation = mediation_checks(dev, holdout)
    nulls, chronology_summary = chronology_controls(holdout, models["Combined"])
    sensitivity = rab_window_sensitivity(dev, holdout)
    windows, events = event_windows(engineered)

    engineered.to_csv(RESULTS / "T466_ENGINEERED_POINTS.csv", index=False)
    eligible.to_csv(RESULTS / "T466_ELIGIBLE_FORECAST_ROWS.csv", index=False)
    model_metrics.to_csv(RESULTS / "T466_MODEL_METRICS.csv", index=False)
    predictions.to_csv(RESULTS / "T466_HOLDOUT_PREDICTIONS.csv", index=False)
    coefficients.to_csv(RESULTS / "T466_MODEL_COEFFICIENTS.csv", index=False)
    mediation.to_csv(RESULTS / "T466_MEDIATION_CHECKS.csv", index=False)
    nulls.to_csv(RESULTS / "T466_CHRONOLOGY_NULL.csv", index=False)
    chronology_summary.to_csv(RESULTS / "T466_CHRONOLOGY_SUMMARY.csv", index=False)
    sensitivity.to_csv(RESULTS / "T466_RAB_WINDOW_SENSITIVITY.csv", index=False)
    windows.to_csv(RESULTS / "T466_EVENT_WINDOWS.csv", index=False)
    events.to_csv(RESULTS / "T466_EVENTS.csv", index=False)

    pooled = model_metrics[model_metrics["battery_id"] == "POOLED"].set_index("model")
    result = {
        "test": "T466 vertical RRDD/RAB connection mediation",
        "source": "NASA PCoE Battery Data Set, primary cohort B0005/B0006/B0007/B0018",
        "development_cells": DEV_CELLS,
        "holdout_cells": HOLDOUT_CELLS,
        "development_rows": len(dev),
        "holdout_rows": len(holdout),
        "forecast_horizon_cycles": HORIZON,
        "connection_damage_display_scale": resistance_scale,
        "local_rab_display_scale": rab_scale,
        "model_metrics_pooled": pooled[[
            "mae", "rmse", "r2", "sign_accuracy",
            "mae_improvement_vs_baseline", "mae_improvement_vs_development_mean",
        ]].to_dict("index"),
        "chronology": chronology_summary.to_dict("records"),
        "rab_window_sensitivity": sensitivity.to_dict("records"),
        "events": events.to_dict("records"),
        "claim_boundary": "Predictive and mediation-compatible only; no causal or universal Time claim.",
    }
    result = json_clean(result)
    (RESULTS / "T466_RESULT.json").write_text(json.dumps(result, indent=2, allow_nan=False), encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
