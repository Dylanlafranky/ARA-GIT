"""Independent validator for T465.

This module intentionally does not import analyze_t465. It traces the source
vectors, reconstructs the mechanical history, refits every frozen model and
rebuilds the saved gate statements.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source" / "4tu_processed"
RESULTS = ROOT / "results"
SAMPLES = ["RF610", "RF613", "RF28", "RF23", "RF68", "RF69", "RF614", "RF615"]
HOLDOUT = ["RF614", "RF615"]
LEVELS = ["t_rel", "et_rel", "ec_rel", "dvv_rel", "k_conn_rel"]
SLOPES = [f"{x}_slope5" for x in LEVELS]
FEATURES = {
    "Elapsed-only": ["pressure_mpa", "pulse_index"],
    "Mechanical state": ["pressure_mpa", "pulse_index", "stress_rel", "strain_rel", "stress_rel_slope5", "strain_rel_slope5"],
    "State + R_AB": ["pressure_mpa", "pulse_index", "stress_rel", "strain_rel", "stress_rel_slope5", "strain_rel_slope5", "rab_mech", "rab_mech_slope5"],
    "State + connection array": ["pressure_mpa", "pulse_index", "stress_rel", "strain_rel", "stress_rel_slope5", "strain_rel_slope5", *LEVELS, *SLOPES],
    "Additive": ["pressure_mpa", "pulse_index", "stress_rel", "strain_rel", "stress_rel_slope5", "strain_rel_slope5", "rab_mech", "rab_mech_slope5", *LEVELS, *SLOPES],
    "Gated interaction": ["pressure_mpa", "pulse_index", "stress_rel", "strain_rel", "stress_rel_slope5", "strain_rel_slope5", "rab_mech", "rab_mech_slope5", *LEVELS, *SLOPES, "rab_x_connection_loss"],
}


def first(folder: Path, pattern: str) -> Path:
    return sorted(folder.glob(pattern))[0]


def vec(path: Path) -> np.ndarray:
    return np.asarray(np.loadtxt(path), dtype=float).reshape(-1)


def weights(frame: pd.DataFrame) -> np.ndarray:
    counts = frame.groupby("sample").size().to_dict()
    return np.asarray([1 / (len(counts) * counts[s]) for s in frame["sample"]], float)


def fit(frame: pd.DataFrame, cols: list[str]) -> dict:
    x = frame[cols].to_numpy(float)
    y = frame["remaining_fraction"].to_numpy(float)
    w = weights(frame)
    means = np.sum(w[:, None] * x, axis=0) / np.sum(w)
    scales = np.sqrt(np.sum(w[:, None] * (x - means) ** 2, axis=0) / np.sum(w))
    scales[scales < 1e-12] = 1
    z = (x - means) / scales
    ym = float(np.sum(w * y) / np.sum(w))
    zw = z * np.sqrt(w)[:, None]
    yw = (y - ym) * np.sqrt(w)
    beta = np.linalg.solve(zw.T @ zw + np.eye(z.shape[1]), zw.T @ yw)
    return {"cols": cols, "means": means, "scales": scales, "ym": ym, "beta": beta}


def predict(model: dict, frame: pd.DataFrame) -> np.ndarray:
    z = (frame[model["cols"]].to_numpy(float) - model["means"]) / model["scales"]
    return model["ym"] + z @ model["beta"]


def score(frame: pd.DataFrame, pred: np.ndarray) -> tuple[float, float]:
    y = frame["remaining_fraction"].to_numpy(float)
    w = weights(frame)
    mae = float(np.sum(w * np.abs(y - pred)) / np.sum(w))
    ym = float(np.sum(w * y) / np.sum(w))
    r2 = 1 - float(np.sum(w * (y - pred) ** 2)) / float(np.sum(w * (y - ym) ** 2))
    return mae, r2


def main() -> None:
    result = json.loads((RESULTS / "T465_RESULT.json").read_text(encoding="utf-8"))
    quality = pd.read_csv(RESULTS / "T465_DATA_QUALITY.csv")
    all_points = pd.read_csv(RESULTS / "T465_ALL_POINTS.csv")
    forecast = pd.read_csv(RESULTS / "T465_FORECAST_ROWS.csv")
    saved_metrics = pd.read_csv(RESULTS / "T465_MODEL_METRICS.csv")
    landmarks = pd.read_csv(RESULTS / "T465_CHILD_LANDMARKS.csv")
    null = pd.read_csv(RESULTS / "T465_CHRONOLOGY_NULL.csv")
    loso = pd.read_csv(RESULTS / "T465_LOSO_TRANSFER.csv")

    checks = 0
    failures: list[str] = []

    def check(name: str, condition: bool) -> None:
        nonlocal checks
        checks += 1
        if not bool(condition):
            failures.append(name)

    check("sample inventory", set(quality["sample"]) == set(SAMPLES))
    check("all point count", len(all_points) == result["total_pulse_rows"])
    check("forecast count", len(forecast) == result["forecast_rows"])

    stress_scale = float(result["stress_scale_development_median"])
    strain_scale = float(result["strain_scale_development_median"])
    for sample in SAMPLES:
        folder = SOURCE / sample
        strain = vec(first(folder, "*strainnew.txt"))
        stress = vec(first(folder, "*Stressnew.txt"))
        event = int(np.argmax(stress))
        qrow = quality[quality["sample"].eq(sample)].iloc[0]
        part = all_points[all_points["sample"].eq(sample)].sort_values("pulse_index")
        check(f"{sample} source row count", len(strain) == int(qrow["pulse_rows"]) == len(part))
        check(f"{sample} event index", event == int(qrow["event_index"]))
        check(f"{sample} stored strain", np.allclose(part["strain"], strain, rtol=0, atol=1e-12))
        check(f"{sample} stored stress", np.allclose(part["stress_mpa"], stress, rtol=0, atol=1e-10))
        check(f"{sample} event ARA", np.isclose(float(part.iloc[event]["parent_ara"]), 2.0, atol=1e-12))
        sr = (strain - strain[0]) / strain_scale
        tr = (stress - stress[0]) / stress_scale
        arc = np.cumsum(np.hypot(np.diff(sr, prepend=sr[0]), np.diff(tr, prepend=tr[0])))
        direct = np.hypot(sr - sr[0], tr - tr[0])
        check(f"{sample} R_AB formula", np.allclose(part["rab_mech"], arc - direct, rtol=1e-9, atol=1e-12))
        lm = landmarks[landmarks["sample"].eq(sample)]
        check(f"{sample} five landmarks", len(lm) == 5)
        check(f"{sample} landmarks precede handover", bool((lm["landmark_index"] < event).all()))

    train = forecast[forecast["split"].eq("Development")]
    test = forecast[forecast["split"].eq("Holdout")]
    for model_name, cols in FEATURES.items():
        model = fit(train, cols)
        pred = predict(model, test)
        mae, r2 = score(test, pred)
        saved = saved_metrics[(saved_metrics["sample"].eq("Combined")) & saved_metrics["model"].eq(model_name)].iloc[0]
        check(f"{model_name} MAE", np.isclose(mae, saved["mae"], rtol=1e-10, atol=1e-12))
        check(f"{model_name} R2", np.isclose(r2, saved["r2"], rtol=1e-10, atol=1e-12))
        for sample in HOLDOUT:
            part = test[test["sample"].eq(sample)]
            sm_mae, sm_r2 = score(part, predict(model, part))
            s = saved_metrics[(saved_metrics["sample"].eq(sample)) & saved_metrics["model"].eq(model_name)].iloc[0]
            check(f"{model_name} {sample} MAE", np.isclose(sm_mae, s["mae"], rtol=1e-10, atol=1e-12))
            check(f"{model_name} {sample} R2", np.isclose(sm_r2, s["r2"], rtol=1e-10, atol=1e-12))

    check("null q025", np.isclose(null["gated_mae"].quantile(0.025), result["null_q025"], atol=1e-12))
    check("null q975", np.isclose(null["gated_mae"].quantile(0.975), result["null_q975"], atol=1e-12))
    check("null p", np.isclose((1 + (null["gated_mae"] <= result["chronology_common_support_gated_mae"]).sum()) / (len(null) + 1), result["null_empirical_better_p"], atol=1e-12))

    combined = saved_metrics[saved_metrics["sample"].eq("Combined")].set_index("model")
    state_mae = float(combined.loc["Mechanical state", "mae"])
    gated_mae = float(combined.loc["Gated interaction", "mae"])
    per = saved_metrics[saved_metrics["sample"].isin(HOLDOUT)].pivot(index="sample", columns="model", values="mae")
    turn_count = landmarks.groupby("sample")["before_failure"].sum()
    lw = loso.pivot(index="sample", columns="model", values="mae_gain_vs_mechanical")
    rebuilt = {
        "G1": all(turn_count[s] >= 4 for s in HOLDOUT),
        "G2": (state_mae - gated_mae) / state_mae >= 0.05 and float(combined.loc["Gated interaction", "r2"]) >= float(combined.loc["Mechanical state", "r2"]),
        "G3": all(per.loc[s, "Gated interaction"] < per.loc[s, "Mechanical state"] for s in HOLDOUT),
        "G4": result["chronology_common_support_gated_mae"] < result["null_q025"],
        "G5": result["chronology_common_support_gated_mae"] < result["reverse_gated_mae"],
        "G6": max(int((lw["Additive"] > 0).sum()), int((lw["Gated interaction"] > 0).sum())) >= 6,
    }
    for gate, value in rebuilt.items():
        check(f"{gate} rebuild", bool(value) == bool(result["gates"][gate]))
    check("gate count", sum(rebuilt.values()) == result["gates_passed"])

    output = {
        "checks": checks,
        "passed": checks - len(failures),
        "failed": len(failures),
        "failures": failures,
        "status": "PASS" if not failures else "FAIL",
    }
    (RESULTS / "T465_VALIDATION.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(json.dumps(output, indent=2))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
