from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import tifffile


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source_raw" / "qDII-CLV3-DR5-E27-LD-SAM7-No-organs.tif"
CHANNELS = ["DIIV", "DR5", "TagBFP", "CLV3"]


def robust01(image: np.ndarray) -> np.ndarray:
    lo, hi = np.percentile(image, [10, 90])
    return np.clip((image - lo) / max(hi - lo, 1e-12), 0, 1)


def main() -> None:
    with tifffile.TiffFile(SOURCE) as tf:
        series = tf.series[0]
        volume = series.asarray()
        imagej = tf.imagej_metadata or {}
        x_resolution = tf.pages[0].tags["XResolution"].value

    if volume.shape[1] != len(CHANNELS):
        raise RuntimeError(f"Expected ZCYX with four channels, received {volume.shape}")

    projections = np.percentile(volume.astype(np.float32), 95, axis=0)
    normalized = np.stack([robust01(img) for img in projections])

    fig, axes = plt.subplots(2, 2, figsize=(11, 10), constrained_layout=True)
    for axis, name, image in zip(axes.flat, CHANNELS, normalized):
        axis.imshow(image, cmap="magma", origin="lower")
        axis.set_title(f"{name}: z-axis 95th-percentile projection")
        axis.set_xlabel("x pixel")
        axis.set_ylabel("y pixel")
    fig.suptitle("T431 source-schema inspection — no candidate angle applied", fontsize=15)
    fig.savefig(ROOT / "T431_SOURCE_CHANNEL_PROJECTIONS.png", dpi=170)
    plt.close(fig)

    numerator, denominator = x_resolution
    pixels_per_micron = numerator / denominator
    summary = {
        "source": SOURCE.name,
        "shape": list(volume.shape),
        "axes": "ZCYX",
        "dtype": str(volume.dtype),
        "channels": CHANNELS,
        "pixels_per_micron": pixels_per_micron,
        "microns_per_pixel": 1.0 / pixels_per_micron,
        "z_spacing_microns": imagej.get("spacing"),
        "projection": "95th percentile through z",
        "channel_quantiles": {
            name: {
                str(q): float(np.percentile(projections[i], q))
                for q in (0, 1, 10, 50, 90, 99, 100)
            }
            for i, name in enumerate(CHANNELS)
        },
    }
    (ROOT / "T431_SOURCE_SCHEMA.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
