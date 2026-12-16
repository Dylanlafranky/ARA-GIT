from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage as ndi


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "extracted_development"


def normalize(image: np.ndarray) -> np.ndarray:
    finite = image[np.isfinite(image)]
    low, high = np.percentile(finite, [1, 99.7])
    return np.clip((image - low) / max(high - low, 1e-9), 0, 1)


def fields(path: Path) -> dict[str, np.ndarray]:
    data = np.load(path)
    maximum = data["maximum"].astype(np.float32)
    dii, pin1, pi, tagbfp, clv3 = maximum
    ratio = (ndi.gaussian_filter(dii, 1.5) + 1) / (ndi.gaussian_filter(tagbfp, 1.5) + 1)
    auxin = -np.log(ratio)
    return {
        "Auxin proxy\n(−log DII/TagBFP)": auxin,
        "PIN1\n(connection/orientation)": pin1,
        "PI\n(cell-wall lineage)": pi,
        "CLV3\n(parent-centre crosscheck)": clv3,
    }


def main() -> None:
    paths = sorted(SOURCE.glob("*_projections.npz"))
    if not paths:
        raise RuntimeError("no extracted development projections")
    fig, axes = plt.subplots(len(paths), 4, figsize=(15, 3.5 * len(paths)), constrained_layout=True)
    axes = np.atleast_2d(axes)
    for row, path in enumerate(paths):
        current = fields(path)
        label = path.stem.replace("_projections", "").replace("_", " ")
        for column, (title, image) in enumerate(current.items()):
            axis = axes[row, column]
            axis.imshow(normalize(image), cmap="magma", origin="upper")
            axis.set_title(title if row == 0 else "")
            axis.set_xlabel("x pixel")
            axis.set_ylabel(f"{label}\ny pixel" if column == 0 else "y pixel")
    fig.suptitle(
        "T432 development-source inspection — raw whole identities; no candidate angle applied",
        fontsize=15,
    )
    output = ROOT / "T432_DEVELOPMENT_SOURCE_INSPECTION.png"
    fig.savefig(output, dpi=150)
    plt.close(fig)
    summary = {
        "files_rendered": [path.name for path in paths],
        "channels": ["auxin proxy", "PIN1", "PI", "CLV3"],
        "candidate_angle_used": False,
        "output": str(output),
    }
    (ROOT / "T432_DEVELOPMENT_SOURCE_INSPECTION.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
