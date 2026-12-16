"""Redraw T441 from frozen derived tables without rerunning Monte Carlo controls."""

from pathlib import Path

import numpy as np
import pandas as pd

import t441_pulsar_spacetime_geometry as t441


root = Path(__file__).resolve().parent
results = root / "results"

histories = {}
positions = []
par_paths = sorted((t441.TIMING_ROOT / "par").glob("*.gls.par"))
par_by_name = {p.name.split("_NANOGrav")[0]: p for p in par_paths}

for path in sorted((t441.RES_ROOT / "res_ave").glob("*.ares")):
    name = path.stem
    history = t441.read_residual(path)
    if len(history) < t441.MIN_PULSAR_BINS or name not in par_by_name:
        continue
    histories[name] = history
    psr, lon, lat = t441.read_position(par_by_name[name])
    positions.append((psr, lon, lat, *t441.unit_vector(lon, lat)))

names = sorted(histories)
pair_frame = pd.read_csv(results / "T441_PAIR_GEOMETRY.csv")
valid = pair_frame.dropna(subset=["pearson_r"]).copy()
temporal = pd.read_csv(results / "T441_TEMPORAL_SLICES.csv")
sky_null = pd.read_csv(results / "T441_SKY_NULL.csv")["sky_permutation"].to_numpy(float)
time_null = pd.read_csv(results / "T441_TIME_NULL.csv")["history_shift"].to_numpy(float)
summary = pd.read_json(results / "T441_SUMMARY.json", typ="series").to_dict()

t441.make_figure(
    names,
    positions,
    histories,
    pair_frame,
    valid,
    temporal,
    sky_null,
    time_null,
    summary,
)
print(results / "T441_GEOMETRY_FIRST.png")
