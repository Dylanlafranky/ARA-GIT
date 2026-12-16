from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source" / "nasa_all"
RESULTS = ROOT / "results"


def cycles_from(value):
    if isinstance(value, np.ndarray):
        return list(value.ravel())
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def datevec(value):
    try:
        parts = np.asarray(value, dtype=float).ravel()
        second = float(parts[5])
        whole_second = int(second)
        microsecond = int(round((second - whole_second) * 1_000_000))
        return datetime(
            int(parts[0]), int(parts[1]), int(parts[2]), int(parts[3]),
            int(parts[4]), whole_second, microsecond,
        )
    except Exception:
        return None


def scalar(value):
    try:
        arr = np.asarray(value).ravel()
        return float(np.real(arr[0])) if arr.size else np.nan
    except Exception:
        return np.nan


def waveform_features(data):
    t = np.asarray(data.get("Time", []), dtype=float).ravel()
    current = np.asarray(data.get("Current_measured", []), dtype=float).ravel()
    voltage = np.asarray(data.get("Voltage_measured", []), dtype=float).ravel()
    temperature = np.asarray(data.get("Temperature_measured", []), dtype=float).ravel()
    n = min(len(t), len(current), len(voltage))
    if n < 2:
        return {
            "ah": np.nan, "wh": np.nan, "duration_s": np.nan,
            "mean_abs_current_a": np.nan, "max_temperature_c": np.nan,
            "temperature_excess_c_s": np.nan, "min_voltage_v": np.nan,
            "max_voltage_v": np.nan,
        }
    t = t[:n]
    current = current[:n]
    voltage = voltage[:n]
    dt = np.diff(t, prepend=t[0])
    ambient_reference = float(np.nanmin(temperature)) if temperature.size else np.nan
    temp_n = min(len(temperature), n)
    temp_excess = np.nan
    if temp_n >= 2:
        temp = temperature[:temp_n]
        temp_excess = float(np.trapezoid(np.clip(temp - ambient_reference, 0, None), t[:temp_n]))
    return {
        "ah": float(abs(np.trapezoid(current, t)) / 3600.0),
        "wh": float(abs(np.trapezoid(current * voltage, t)) / 3600.0),
        "duration_s": float(t[-1] - t[0]),
        "mean_abs_current_a": float(np.nanmean(np.abs(current))),
        "max_temperature_c": float(np.nanmax(temperature)) if temperature.size else np.nan,
        "temperature_excess_c_s": temp_excess,
        "min_voltage_v": float(np.nanmin(voltage)),
        "max_voltage_v": float(np.nanmax(voltage)),
    }


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    selected = {}
    for path in sorted(SOURCE.rglob("B*.mat")):
        # The second and third NASA archives duplicate B0025-B0028 byte-for-byte.
        # Sorting means the complete 25-44 archive is retained for those ids.
        selected[path.stem] = path

    rows = []
    for battery_id, path in sorted(selected.items()):
        loaded = loadmat(path, simplify_cells=True)
        root_key = battery_id if battery_id in loaded else next(
            key for key in loaded if not key.startswith("__")
        )
        root_value = loaded[root_key]
        cycles = cycles_from(root_value["cycle"] if isinstance(root_value, dict) else root_value)
        last_charge = None
        last_impedance = None
        discharge_index = 0
        first_stamp = None

        for operation_index, cycle in enumerate(cycles):
            if not isinstance(cycle, dict):
                continue
            kind = str(cycle.get("type", "")).strip().lower()
            stamp = datevec(cycle.get("time"))
            if stamp is not None and first_stamp is None:
                first_stamp = stamp
            data = cycle.get("data", {})
            if not isinstance(data, dict):
                continue
            if kind == "charge":
                last_charge = {
                    **waveform_features(data),
                    "timestamp": stamp,
                    "operation_index": operation_index,
                }
            elif kind == "impedance":
                last_impedance = {
                    "re_ohm": scalar(data.get("Re")),
                    "rct_ohm": scalar(data.get("Rct")),
                    "timestamp": stamp,
                    "operation_index": operation_index,
                }
            elif kind == "discharge":
                features = waveform_features(data)
                row = {
                    "battery_id": battery_id,
                    "group": path.parent.name,
                    "source_file": str(path.relative_to(ROOT)),
                    "operation_index": operation_index,
                    "discharge_index": discharge_index,
                    "timestamp": stamp.isoformat() if stamp else None,
                    "elapsed_days": (
                        (stamp - first_stamp).total_seconds() / 86400.0
                        if stamp is not None and first_stamp is not None else np.nan
                    ),
                    "ambient_temperature_c": scalar(cycle.get("ambient_temperature")),
                    "capacity_ah": scalar(data.get("Capacity")),
                    "discharge_ah": features["ah"],
                    "discharge_wh": features["wh"],
                    "discharge_duration_s": features["duration_s"],
                    "discharge_mean_abs_current_a": features["mean_abs_current_a"],
                    "discharge_max_temperature_c": features["max_temperature_c"],
                    "discharge_temperature_excess_c_s": features["temperature_excess_c_s"],
                    "discharge_min_voltage_v": features["min_voltage_v"],
                    "discharge_max_voltage_v": features["max_voltage_v"],
                }
                if last_charge is not None:
                    row.update({
                        "charge_ah": last_charge["ah"],
                        "charge_wh": last_charge["wh"],
                        "charge_duration_s": last_charge["duration_s"],
                        "charge_mean_abs_current_a": last_charge["mean_abs_current_a"],
                        "charge_max_temperature_c": last_charge["max_temperature_c"],
                        "charge_temperature_excess_c_s": last_charge["temperature_excess_c_s"],
                        "charge_min_voltage_v": last_charge["min_voltage_v"],
                        "charge_max_voltage_v": last_charge["max_voltage_v"],
                        "charge_age_operations": operation_index - last_charge["operation_index"],
                        "charge_age_hours": (
                            (stamp - last_charge["timestamp"]).total_seconds() / 3600.0
                            if stamp is not None and last_charge["timestamp"] is not None else np.nan
                        ),
                    })
                else:
                    row.update({key: np.nan for key in [
                        "charge_ah", "charge_wh", "charge_duration_s",
                        "charge_mean_abs_current_a", "charge_max_temperature_c",
                        "charge_temperature_excess_c_s", "charge_age_operations",
                        "charge_age_hours", "charge_min_voltage_v", "charge_max_voltage_v",
                    ]})
                if last_impedance is not None:
                    row.update({
                        "re_ohm": last_impedance["re_ohm"],
                        "rct_ohm": last_impedance["rct_ohm"],
                        "impedance_age_operations": operation_index - last_impedance["operation_index"],
                        "impedance_age_hours": (
                            (stamp - last_impedance["timestamp"]).total_seconds() / 3600.0
                            if stamp is not None and last_impedance["timestamp"] is not None else np.nan
                        ),
                    })
                else:
                    row.update({key: np.nan for key in [
                        "re_ohm", "rct_ohm", "impedance_age_operations",
                        "impedance_age_hours",
                    ]})
                rows.append(row)
                discharge_index += 1

    frame = pd.DataFrame(rows).sort_values(["battery_id", "discharge_index"])
    frame["energy_efficiency"] = frame["discharge_wh"] / frame["charge_wh"]
    frame["capacity_change_1"] = frame.groupby("battery_id")["capacity_ah"].diff()
    frame["re_change_1"] = frame.groupby("battery_id")["re_ohm"].diff()
    frame["rct_change_1"] = frame.groupby("battery_id")["rct_ohm"].diff()
    frame.to_csv(RESULTS / "T466_CYCLE_TABLE_RAW.csv", index=False)

    quality = frame.groupby("battery_id", as_index=False).agg(
        rows=("capacity_ah", "size"),
        capacity_complete=("capacity_ah", lambda x: int(x.notna().sum())),
        charge_complete=("charge_wh", lambda x: int(x.notna().sum())),
        impedance_complete=("rct_ohm", lambda x: int(x.notna().sum())),
        first_capacity_ah=("capacity_ah", "first"),
        last_capacity_ah=("capacity_ah", "last"),
        min_capacity_ah=("capacity_ah", "min"),
        max_capacity_ah=("capacity_ah", "max"),
        median_impedance_age_ops=("impedance_age_operations", "median"),
        max_impedance_age_ops=("impedance_age_operations", "max"),
        elapsed_days=("elapsed_days", "max"),
    )
    quality["charge_coverage"] = quality["charge_complete"] / quality["rows"]
    quality["impedance_coverage"] = quality["impedance_complete"] / quality["rows"]
    quality.to_csv(RESULTS / "T466_ALIGNMENT_QUALITY.csv", index=False)
    print(quality.to_string(index=False))


if __name__ == "__main__":
    main()
