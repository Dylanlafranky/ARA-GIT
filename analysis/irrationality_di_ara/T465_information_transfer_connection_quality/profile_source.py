from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "source"


def mechanical_time(raw: np.ndarray) -> np.ndarray:
    absolute = raw[:, 10] * 3600.0 + raw[:, 11] * 60.0 + raw[:, 12] + raw[:, 13]
    out = absolute.copy()
    for i in range(1, len(out)):
        if out[i] < out[i - 1] - 12 * 3600:
            out[i:] += 24 * 3600
    return out - out[0]


def main() -> None:
    mech_path = SOURCE / "MR14_Granitoid_CR0p05_2.txt"
    ae_path = SOURCE / "MR14_AE_catalog.csv"
    raw = np.loadtxt(mech_path)
    ae = pd.read_csv(ae_path)
    time = mechanical_time(raw)
    axial_displacement = raw[:, 14]
    shear_displacement = axial_displacement * np.cos(np.deg2rad(30.0))
    shear_velocity = np.gradient(shear_displacement, time)
    pressure_inlet = (raw[:, 2] - raw[0, 2]) * 1e-3
    flow_inlet = raw[:, 8]

    print({
        "mechanical_rows": int(len(raw)),
        "mechanical_columns": int(raw.shape[1]),
        "time_min_s": float(time.min()),
        "time_max_s": float(time.max()),
        "median_dt_s": float(np.median(np.diff(time))),
        "nonpositive_dt": int(np.sum(np.diff(time) <= 0)),
        "ae_rows": int(len(ae)),
        "ae_time_min_s": float(ae.time_s.min()),
        "ae_time_max_s": float(ae.time_s.max()),
        "ae_amp_min": float(ae.amplitude_V.min()),
        "ae_amp_median": float(ae.amplitude_V.median()),
        "ae_amp_max": float(ae.amplitude_V.max()),
        "pressure_inlet_min_mpa": float(pressure_inlet.min()),
        "pressure_inlet_max_mpa": float(pressure_inlet.max()),
        "flow_inlet_min": float(flow_inlet.min()),
        "flow_inlet_max": float(flow_inlet.max()),
        "shear_displacement_min": float(shear_displacement.min()),
        "shear_displacement_max": float(shear_displacement.max()),
        "max_abs_shear_velocity": float(np.max(np.abs(shear_velocity))),
        "max_abs_shear_velocity_time_s": float(time[np.argmax(np.abs(shear_velocity))]),
    })


if __name__ == "__main__":
    main()
