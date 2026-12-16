from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import imagecodecs

# czifile 2019 uses the old codec name; current imagecodecs exposes the same
# decoder under the explicit JPEG-XR name.
if not hasattr(imagecodecs, "jxr_decode"):
    imagecodecs.jxr_decode = imagecodecs.jpegxr_decode

import czifile
import numpy as np


ROOT = Path(__file__).resolve().parent
SOURCE = Path(r"F:\SystemFormulaFolder\_data_cache\zenodo_3737795_T432")
CHANNELS = ["DII", "PIN1", "PI", "TagBFP", "CLV3"]


def md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def spatial_scale(metadata: str) -> dict[str, float]:
    result: dict[str, float] = {}
    try:
        root = ET.fromstring(metadata)
    except ET.ParseError:
        return result
    for element in root.iter():
        if local_name(element.tag) != "Distance":
            continue
        axis = element.attrib.get("Id", "")
        for child in element:
            if local_name(child.tag) == "Value" and child.text:
                result[f"{axis}_metres_per_pixel"] = float(child.text)
    return result


def parse_identity(path: Path) -> tuple[str, int]:
    match = re.search(r"(E\d+-LD-SAM\d+)(?:-T(\d+))?\.czi$", path.name)
    if not match:
        raise ValueError(path.name)
    return match.group(1), int(match.group(2) or 0)


def canonical_czyx(array: np.ndarray, axes: str) -> np.ndarray:
    current = array
    current_axes = list(axes)
    # Remove every non-spatial/non-channel axis only when it is singleton.
    for index in range(len(current_axes) - 1, -1, -1):
        if current_axes[index] not in {"C", "Z", "Y", "X"}:
            if current.shape[index] != 1:
                raise RuntimeError(
                    f"unsupported non-singleton CZI axis {current_axes[index]}={current.shape[index]}"
                )
            current = np.take(current, 0, axis=index)
            current_axes.pop(index)
    if set(current_axes) != {"C", "Z", "Y", "X"}:
        raise RuntimeError(f"expected CZYX after squeeze, got {''.join(current_axes)} {current.shape}")
    permutation = [current_axes.index(axis) for axis in "CZYX"]
    return np.transpose(current, permutation)


def extract(path: Path, output_dir: Path) -> dict:
    identity, hour = parse_identity(path)
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / f"{identity}_T{hour:02d}_projections.npz"
    metadata_output = output.with_suffix(".json")
    if output.exists() and metadata_output.exists():
        print(f"existing {output.name}", flush=True)
        return json.loads(metadata_output.read_text(encoding="utf-8"))

    mmap_path = output_dir / f".{identity}_T{hour:02d}_working.bin"
    print(f"reading {path.name}", flush=True)
    with czifile.CziFile(path) as czi:
        axes = czi.axes
        shape = tuple(int(value) for value in czi.shape)
        dtype = str(czi.dtype)
        metadata_text = czi.metadata()
        array = czi.asarray(out=str(mmap_path), max_workers=max(1, (os.cpu_count() or 2) // 2))
        czyx = canonical_czyx(array, axes)
        if czyx.shape[0] != 5:
            raise RuntimeError(f"expected five channels, got {czyx.shape}")
        maximum = np.max(czyx, axis=1)
        mean = np.mean(czyx, axis=1, dtype=np.float32)
        np.savez_compressed(
            output,
            maximum=maximum,
            mean=mean,
            channel_names=np.asarray(CHANNELS),
        )
        del czyx, array

    mmap_path.unlink(missing_ok=True)
    record = {
        "identity": identity,
        "hour": hour,
        "source_file": str(path),
        "source_md5": md5(path),
        "czi_axes": axes,
        "czi_shape": shape,
        "czi_dtype": dtype,
        "channel_names": CHANNELS,
        "projection_rule": "maximum and arithmetic mean over the full Z stack; no angular prior",
        "spatial_scale": spatial_scale(metadata_text),
        "output_file": str(output),
    }
    metadata_output.write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(f"wrote {output.name} {maximum.shape}", flush=True)
    return record


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cohort", choices=["E35", "E37", "all"], default="E35")
    args = parser.parse_args()
    selected = []
    for path in sorted(SOURCE.glob("qDII-CLV3-PIN1-PI-*.czi")):
        identity, _ = parse_identity(path)
        if args.cohort == "all" or identity.startswith(args.cohort):
            selected.append(path)
    expected = 8 if args.cohort in {"E35", "E37"} else 16
    if len(selected) != expected:
        raise RuntimeError(f"expected {expected} complete files for {args.cohort}, found {len(selected)}")
    output_dir = ROOT / ("extracted_development" if args.cohort == "E35" else "extracted_holdout")
    records = [extract(path, output_dir) for path in selected]
    (output_dir / "projection_manifest.json").write_text(
        json.dumps(records, indent=2), encoding="utf-8"
    )
    print(f"wrote projection manifest for {len(records)} files", flush=True)


if __name__ == "__main__":
    main()
