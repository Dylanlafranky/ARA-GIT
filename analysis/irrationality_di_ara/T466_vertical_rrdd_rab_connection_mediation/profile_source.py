from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source" / "nasa_all"
RESULTS = ROOT / "results"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def as_cycle_list(value):
    if isinstance(value, np.ndarray):
        return list(value.ravel())
    if isinstance(value, (list, tuple)):
        return list(value)
    return [value]


def datevec_to_iso(value):
    try:
        parts = np.asarray(value, dtype=float).ravel()
        if len(parts) < 6:
            return None
        second = float(parts[5])
        whole_second = int(second)
        microsecond = int(round((second - whole_second) * 1_000_000))
        stamp = datetime(
            int(parts[0]), int(parts[1]), int(parts[2]),
            int(parts[3]), int(parts[4]), whole_second, microsecond,
        )
        return stamp.isoformat()
    except Exception:
        return None


def scalar(value):
    try:
        arr = np.asarray(value).ravel()
        if arr.size == 0:
            return np.nan
        return float(np.real(arr[0]))
    except Exception:
        return np.nan


def numeric_summary(values):
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    if arr.size == 0:
        return {"n": 0, "min": None, "median": None, "max": None}
    return {
        "n": int(arr.size),
        "min": float(np.min(arr)),
        "median": float(np.median(arr)),
        "max": float(np.max(arr)),
    }


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    mat_files = sorted(SOURCE.rglob("B*.mat"))
    rows = []
    details = []

    for path in mat_files:
        battery_id = path.stem
        group = path.parent.name
        loaded = loadmat(path, simplify_cells=True)
        root_key = battery_id if battery_id in loaded else next(
            key for key in loaded if not key.startswith("__")
        )
        root_value = loaded[root_key]
        cycles = as_cycle_list(root_value["cycle"] if isinstance(root_value, dict) else root_value)

        counts = {"charge": 0, "discharge": 0, "impedance": 0, "other": 0}
        operation_times = []
        capacity = []
        charge_ah = []
        charge_wh = []
        discharge_ah = []
        discharge_wh = []
        max_temperature = []
        re_values = []
        rct_values = []
        missing = {"charge": 0, "discharge": 0, "impedance": 0}

        for cycle in cycles:
            if not isinstance(cycle, dict):
                counts["other"] += 1
                continue
            operation = str(cycle.get("type", "other")).strip().lower()
            operation = operation if operation in counts else "other"
            counts[operation] += 1
            stamp = datevec_to_iso(cycle.get("time"))
            operation_times.append(stamp)
            data = cycle.get("data", {})
            if not isinstance(data, dict):
                if operation in missing:
                    missing[operation] += 1
                continue

            if operation in {"charge", "discharge"}:
                t = np.asarray(data.get("Time", []), dtype=float).ravel()
                current = np.asarray(data.get("Current_measured", []), dtype=float).ravel()
                voltage = np.asarray(data.get("Voltage_measured", []), dtype=float).ravel()
                temperature = np.asarray(data.get("Temperature_measured", []), dtype=float).ravel()
                n = min(len(t), len(current), len(voltage))
                if n >= 2:
                    ah = float(abs(np.trapezoid(current[:n], t[:n])) / 3600.0)
                    wh = float(abs(np.trapezoid(current[:n] * voltage[:n], t[:n])) / 3600.0)
                    if operation == "charge":
                        charge_ah.append(ah)
                        charge_wh.append(wh)
                    else:
                        discharge_ah.append(ah)
                        discharge_wh.append(wh)
                else:
                    missing[operation] += 1
                if temperature.size:
                    max_temperature.append(float(np.nanmax(temperature)))
                if operation == "discharge":
                    capacity.append(scalar(data.get("Capacity")))
            elif operation == "impedance":
                re_value = scalar(data.get("Re"))
                rct_value = scalar(data.get("Rct"))
                re_values.append(re_value)
                rct_values.append(rct_value)
                if not np.isfinite(re_value) or not np.isfinite(rct_value):
                    missing[operation] += 1

        valid_times = [value for value in operation_times if value]
        cap = np.asarray(capacity, dtype=float)
        cap = cap[np.isfinite(cap)]
        row = {
            "battery_id": battery_id,
            "group": group,
            "path": str(path.relative_to(ROOT)),
            "sha256": file_sha256(path),
            "bytes": path.stat().st_size,
            "cycles_total": len(cycles),
            "charge_cycles": counts["charge"],
            "discharge_cycles": counts["discharge"],
            "impedance_cycles": counts["impedance"],
            "other_cycles": counts["other"],
            "first_timestamp": min(valid_times) if valid_times else None,
            "last_timestamp": max(valid_times) if valid_times else None,
            "timestamp_missing": sum(value is None for value in operation_times),
            "timestamp_nonmonotonic": int(valid_times != sorted(valid_times)),
            "capacity_n": int(cap.size),
            "capacity_first_ah": float(cap[0]) if cap.size else None,
            "capacity_last_ah": float(cap[-1]) if cap.size else None,
            "capacity_min_ah": float(np.min(cap)) if cap.size else None,
            "capacity_max_ah": float(np.max(cap)) if cap.size else None,
            "capacity_outside_0_2p5": int(np.sum((cap <= 0) | (cap > 2.5))) if cap.size else 0,
            "charge_missing_waveform": missing["charge"],
            "discharge_missing_waveform": missing["discharge"],
            "impedance_missing_re_or_rct": missing["impedance"],
            "charge_ah_n": int(np.sum(np.isfinite(charge_ah))),
            "discharge_ah_n": int(np.sum(np.isfinite(discharge_ah))),
            "re_n": int(np.sum(np.isfinite(re_values))),
            "rct_n": int(np.sum(np.isfinite(rct_values))),
        }
        rows.append(row)
        details.append({
            "battery_id": battery_id,
            "group": group,
            "capacity_ah": numeric_summary(capacity),
            "charge_ah": numeric_summary(charge_ah),
            "charge_wh": numeric_summary(charge_wh),
            "discharge_ah": numeric_summary(discharge_ah),
            "discharge_wh": numeric_summary(discharge_wh),
            "max_temperature_c": numeric_summary(max_temperature),
            "electrolyte_resistance_re_ohm": numeric_summary(re_values),
            "charge_transfer_resistance_rct_ohm": numeric_summary(rct_values),
        })

    frame = pd.DataFrame(rows).sort_values(["battery_id", "group"])
    frame.to_csv(RESULTS / "T466_SOURCE_PROFILE.csv", index=False)

    duplicate_ids = {
        key: group[["group", "path", "sha256"]].to_dict("records")
        for key, group in frame.groupby("battery_id")
        if len(group) > 1
    }
    payload = {
        "source_root": str(SOURCE.relative_to(ROOT)),
        "mat_file_count": len(mat_files),
        "unique_battery_count": int(frame["battery_id"].nunique()),
        "duplicate_battery_ids": duplicate_ids,
        "cells_with_charge_discharge_impedance": int(
            ((frame.charge_cycles > 0) & (frame.discharge_cycles > 0) & (frame.impedance_cycles > 0)).sum()
        ),
        "cells_with_capacity_and_impedance": int(
            ((frame.capacity_n > 0) & (frame.re_n > 0) & (frame.rct_n > 0)).sum()
        ),
        "rows": rows,
        "summaries": details,
    }
    (RESULTS / "T466_SOURCE_PROFILE.json").write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )
    print(json.dumps({
        "mat_files": payload["mat_file_count"],
        "unique_batteries": payload["unique_battery_count"],
        "complete_three_profile_files": payload["cells_with_charge_discharge_impedance"],
        "capacity_plus_impedance_files": payload["cells_with_capacity_and_impedance"],
        "duplicate_ids": list(duplicate_ids),
    }, indent=2))


if __name__ == "__main__":
    main()
