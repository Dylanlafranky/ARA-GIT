"""Retrieve the four public geometric vector tables from JPL Horizons, in sequence."""
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import urlopen
import csv
import gzip
import hashlib
import json
import time

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
CASES = {"Juno": (-61, "2013-10-09 19:22"), "BepiColombo": (-121, "2020-04-10 04:26")}


def fetch(name, target, center, mid, dt):
    dst = DATA / (name+".json.gz")
    meta = DATA / (name+".json")
    if dst.exists() and meta.exists():
        record = json.loads(meta.read_text(encoding="utf8"))
        assert hashlib.sha256(gzip.decompress(dst.read_bytes())).hexdigest() == record["sha256"]
        print(name, "cached")
        return
    start, end = mid-timedelta(hours=8), mid+timedelta(hours=8)
    n = int((end-start).total_seconds()/dt)
    args = dict(format="json", COMMAND=str(target), OBJ_DATA="NO",
                MAKE_EPHEM="YES", EPHEM_TYPE="VECTORS", CENTER=f"'500@{center}'",
                START_TIME=f"'{start:%Y-%m-%d %H:%M}'", STOP_TIME=f"'{end:%Y-%m-%d %H:%M}'",
                STEP_SIZE=f"'{n}'", REF_PLANE="FRAME", REF_SYSTEM="ICRF", TIME_TYPE="TDB",
                OUT_UNITS="KM-S", VEC_TABLE="2", VEC_CORR="NONE", CSV_FORMAT="YES")
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urlencode(args, quote_via=quote)
    print(name, url, flush=True)
    with urlopen(url, timeout=90) as f:
        raw = f.read()
    result = json.loads(raw)
    block = result.get("result", "")
    if "$$SOE" not in block:
        raise ValueError(result.get("error", block[:800]))
    header, body = block.split("$$SOE")
    print(header[:890], flush=True)
    assert f"({target})" in header and f"({center})" in header
    assert "KM-S" in header and "ICRF" in header and "TDB" in header
    rows = list(csv.reader(body.split("$$EOE")[0].strip().splitlines(), skipinitialspace=True))
    assert len(rows) == n+1
    jd = 2451545 + (start-datetime(2000, 1, 1, 12)).total_seconds()/86400
    assert max(abs(float(row[0])-(jd+i*dt/86400)) for i,row in enumerate(rows)) < 2e-9
    digest = hashlib.sha256(raw).hexdigest()
    with dst.open("xb") as f:
        f.write(gzip.compress(raw, mtime=0))
    info = dict(url=url, sha256=digest, start_tdb=str(start), step_seconds=dt, rows=len(rows),
                target=target, center=center, header=header.strip().splitlines())
    with meta.open("x", encoding="utf8") as f:
        f.write(json.dumps(info, indent=2)+"\n")
    time.sleep(1)


if __name__ == "__main__":
    DATA.mkdir(exist_ok=True)
    for mission, (target, t) in CASES.items():
        middle = datetime.fromisoformat(t)
        fetch(mission, target, 399, middle, 10)
        fetch(mission+"_Earth", 399, 10, middle, 120)

