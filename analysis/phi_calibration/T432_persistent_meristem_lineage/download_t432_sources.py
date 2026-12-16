from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEST = Path(r"F:\SystemFormulaFolder\_data_cache\zenodo_3737795_T432")
BASE = "https://zenodo.org/records/3737795/files/{name}?download=1"

FILES = {
    "qDII-CLV3-PIN1-PI-E35-LD-SAM4.czi": "6c7e4057211ad1b10f7c86a68199ac1a",
    "qDII-CLV3-PIN1-PI-E35-LD-SAM4-T5.czi": "02e6cadecdf48c84dade3430d15d63f1",
    "qDII-CLV3-PIN1-PI-E35-LD-SAM4-T10.czi": "49ad820ad40fdae12e4ff7101367dd41",
    "qDII-CLV3-PIN1-PI-E35-LD-SAM4-T14.czi": "a8b1bb25012ccca3b9e997a6ac4d3144",
    "qDII-CLV3-PIN1-PI-E35-LD-SAM6.czi": "4955a48f723ee6973605b016558792b2",
    "qDII-CLV3-PIN1-PI-E35-LD-SAM6-T5.czi": "95ccad7eda4a30f9f0c45ba03eed22da",
    "qDII-CLV3-PIN1-PI-E35-LD-SAM6-T10.czi": "5bf2918c85a497c3ab4a5201f02b6e11",
    "qDII-CLV3-PIN1-PI-E35-LD-SAM6-T14.czi": "9ff5bd0f8f27c6b274414a4440490114",
    "qDII-CLV3-PIN1-PI-E37-LD-SAM5.czi": "93bc9a4638aa6257e0201f0d1e2b730c",
    "qDII-CLV3-PIN1-PI-E37-LD-SAM5-T5.czi": "605b84a9a89f4051dad4b141f73d9679",
    "qDII-CLV3-PIN1-PI-E37-LD-SAM5-T10.czi": "3e79595a48e0913b1b41a3158aea11c2",
    "qDII-CLV3-PIN1-PI-E37-LD-SAM5-T14.czi": "356695b5aca3f68538a8fc61e48ab93e",
    "qDII-CLV3-PIN1-PI-E37-LD-SAM7.czi": "9be38b2bcbf87bc96514732cd63a1b1e",
    "qDII-CLV3-PIN1-PI-E37-LD-SAM7-T5.czi": "27f31bba823016396de82b19b3f88314",
    "qDII-CLV3-PIN1-PI-E37-LD-SAM7-T10.czi": "06d97f041738ccab15f72312094854db",
    "qDII-CLV3-PIN1-PI-E37-LD-SAM7-T14.czi": "47d51256ede65e3ad605ef050a8b6f16",
}


def md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(name: str, expected: str) -> dict:
    target = DEST / name
    part = target.with_suffix(target.suffix + ".part")
    if target.exists() and md5(target) == expected:
        print(f"verified existing {name}", flush=True)
        return {"name": name, "md5": expected, "bytes": target.stat().st_size, "status": "verified"}

    existing = part.stat().st_size if part.exists() else 0
    request = urllib.request.Request(BASE.format(name=name))
    if existing:
        request.add_header("Range", f"bytes={existing}-")
    with urllib.request.urlopen(request, timeout=120) as response:
        status = getattr(response, "status", 200)
        if existing and status != 206:
            existing = 0
            mode = "wb"
        else:
            mode = "ab" if existing else "wb"
        total_header = response.headers.get("Content-Length")
        total = existing + int(total_header) if total_header else 0
        written = existing
        last_report = written
        started = time.time()
        with part.open(mode) as handle:
            while True:
                chunk = response.read(8 * 1024 * 1024)
                if not chunk:
                    break
                handle.write(chunk)
                written += len(chunk)
                if written - last_report >= 64 * 1024 * 1024:
                    pct = 100 * written / total if total else 0
                    rate = (written - existing) / max(time.time() - started, 1) / 1024 / 1024
                    print(f"{name}: {written/1024/1024:.0f} MiB {pct:.1f}% {rate:.1f} MiB/s", flush=True)
                    last_report = written
    actual = md5(part)
    if actual != expected:
        raise RuntimeError(f"MD5 mismatch for {name}: {actual} != {expected}")
    os.replace(part, target)
    print(f"complete {name}: {target.stat().st_size/1024/1024:.1f} MiB", flush=True)
    return {"name": name, "md5": actual, "bytes": target.stat().st_size, "status": "downloaded"}


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    rows = []
    print(f"downloading {len(FILES)} frozen files with four concurrent public transfers", flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(download, name, expected): name for name, expected in FILES.items()}
        for index, future in enumerate(as_completed(futures), start=1):
            name = futures[future]
            rows.append(future.result())
            print(f"verified {index}/{len(FILES)}: {name}", flush=True)
    rows.sort(key=lambda row: row["name"])
    manifest = {
        "source": "Zenodo 10.5281/zenodo.3737795",
        "base_url": BASE,
        "downloaded_at_unix": time.time(),
        "files": rows,
    }
    (ROOT / "T432_SOURCE_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"wrote {ROOT / 'T432_SOURCE_MANIFEST.json'}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr, flush=True)
        raise
