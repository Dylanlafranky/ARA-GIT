from __future__ import annotations

import hashlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
T442 = HERE.parent / "T442_ng15_optimal_geometry"
sys.path[:0] = [str(HERE / ".pydeps"), str(T442 / ".pydeps")]

import pyarrow.feather as feather
import pandas as pd


FILES = [
    T442
    / "source_repo"
    / "data_release"
    / "figure_9"
    / "scos_results"
    / "scos_results_500.feather",
    T442
    / "source_repo"
    / "data_release"
    / "figure_9"
    / "mcos_results"
    / "mcos_results_500.feather",
]


for source in FILES:
    table = feather.read_table(source)
    print(f"\nFILE {source.name}")
    print(f"bytes {source.stat().st_size}")
    print(f"sha256 {hashlib.sha256(source.read_bytes()).hexdigest()}")
    print(f"rows {table.num_rows} cols {table.num_columns}")
    print(table.schema)
    print("HEAD", table.slice(0, 5).to_pydict())
    for column_name in table.column_names:
        column = table[column_name]
        print(
            column_name,
            "nulls",
            column.null_count,
            "unique",
            len(column.unique()),
        )

    frame = table.to_pandas()
    groups = (
        frame.groupby(
            ["jobnumber", "start_time", "end_time", "number_of_psrs"],
            as_index=False,
        )
        .size()
        .sort_values("jobnumber")
    )
    groups["years"] = (groups["end_time"] - groups["start_time"]) / 365.25
    print("GROUPS")
    print(groups.to_string(index=False))
    print("exact_duplicate_rows", int(frame.duplicated().sum()))
    print(
        "duplicate_posterior_grain",
        int(
            frame.duplicated(
                subset=["jobnumber", "start_time", "end_time", "HD_SNR"]
            ).sum()
        ),
    )
