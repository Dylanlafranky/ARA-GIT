"""Independent file-level validation for the frozen T460 outputs."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def main() -> None:
    result = json.loads((RESULTS / "T460_RESULT.json").read_text(encoding="utf-8"))
    sweep = pd.read_csv(RESULTS / "T460_ARA_SWEEP.csv")
    classes = pd.read_csv(RESULTS / "T460_CAUSAL_CLASSES.csv", keep_default_na=False)
    invariance = pd.read_csv(RESULTS / "T460_LORENTZ_INVARIANCE.csv")
    boundaries = pd.read_csv(RESULTS / "T460_BOUNDARY_CONTROLS.csv")

    assert len(sweep) == 10_001
    assert np.allclose(sweep["space_expansion_ara"] + sweep["time_connection_ara"], 2.0)
    assert set(classes["causal_class"]) == {"timelike", "null", "spacelike"}
    assert np.max(np.abs(invariance["minkowski_error"])) < 1e-12

    light = boundaries[boundaries["candidate_boundary"] == "light c boundary"]
    false = boundaries[boundaries["candidate_boundary"] != "light c boundary"]
    assert np.allclose(light["observed_speed_over_c"], 1.0)
    assert np.max(np.abs(false["change_from_native"])) > 0.1
    assert result["result"]["all_exact_tests_pass"] is True

    print("T460 validation passed: exact crosswalk, causal classes and controls are internally consistent.")


if __name__ == "__main__":
    main()
