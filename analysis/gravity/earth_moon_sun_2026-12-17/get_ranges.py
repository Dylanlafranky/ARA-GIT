"""Save geocentric distances for the quarter-step follow-up. Only optional retrieval uses a network."""
import csv
import io
import json
from datetime import date, datetime, timedelta
from hashlib import sha256
from math import hypot
from pathlib import Path
import sys
from urllib.parse import quote, urlencode
from urllib.request import urlopen

DEST = Path(__file__).resolve().parent / "data"


def read_body(target, start, stop, dt, center=399):
    center_name = {399: "Earth", 301: "Moon"}[center]
    params = dict(format="json", COMMAND=str(target), OBJ_DATA="NO",
                  MAKE_EPHEM="YES", EPHEM_TYPE="VECTORS", CENTER=f"'500@{center}'",
                  START_TIME=f"'{start}'", STOP_TIME=f"'{stop}'", STEP_SIZE=f"'{dt}'",
                  REF_PLANE="FRAME", REF_SYSTEM="ICRF", TIME_TYPE="TDB",
                  OUT_UNITS="KM-S", VEC_TABLE="1", VEC_CORR="NONE", CSV_FORMAT="YES")
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urlencode(params, quote_via=quote)
    print(url, flush=True)
    with urlopen(url, timeout=95) as stream:
        page = json.load(stream)
    text = page.get("result", "")
    if "$$SOE" not in text:
        raise ValueError(page.get("error", text[:500]))
    header, rest = text.split("$$SOE")
    rows = rest.split("$$EOE")[0].strip()
    assert f"({target})" in header and f"{center_name} ({center})" in header
    assert "KM-S" in header and "ICRF" in header
    result = []
    for r in csv.reader(rows.splitlines(), skipinitialspace=True):
        xyz = tuple(float(x) for x in r[2:5])
        result.append((float(r[0]), hypot(*xyz), xyz))
    print(len(result), header[:366], flush=True)
    meta = dict(url=url, signature=page["signature"], header=header.strip().splitlines())
    return result, meta


def save(start, stop, name, daily, minutes=False):
    dt = "1 d" if daily else "10 m"
    step = timedelta(days=1) if daily else timedelta(minutes=10)
    if minutes:
        dt, step = "1 m", timedelta(minutes=1)
    jd = 2451544.5 + (start - date(2000, 1, 1)).days
    midnight = datetime.combine(start, datetime.min.time())
    moon, lunar = read_body(301, start, stop, dt)
    sun, solar = read_body(10, start, stop, dt)
    assert len(moon) == len(sun) == (stop - start) // step + 1
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["tdb", "moon_km", "sun_km"])
    for i, ((j, m, _), (k, s, _)) in enumerate(zip(moon, sun)):
        delta = step * i
        assert j == k and abs(j - jd - delta / timedelta(days=1)) < 2e-9
        assert 350000 < m < 410000 and 147000000 < s < 153000000
        writer.writerow([(midnight + delta).isoformat(timespec="minutes"), m, s])
    data = buf.getvalue().encode("ascii")
    meta = dict(moon=lunar, sun=solar, rows=len(moon), sha256=sha256(data).hexdigest())
    DEST.mkdir(exist_ok=True)
    output = DEST / f"{name}.csv"
    if output.exists():
        if output.read_bytes() != data:
            raise ValueError("Source changed, keep archived data.")
    else:
        output.write_bytes(data)
    log = output.with_suffix(".json")
    if not log.exists():
        log.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    if not daily and not minutes:
        # Keep both directions at the minimum for comparing angles in the sky.
        i = min(range(len(moon)), key=lambda i:sun[i][1]/moon[i][1])
        sight = dict(source=log.name, tdb=(midnight+i*step).isoformat(timespec="minutes"),
                     moon_km=moon[i][2],sun_km=sun[i][2])
        dest = DEST / f"sightlines_{name}.json"
        if not dest.exists():
            dest.write_text(json.dumps(sight,indent=2)+"\n", encoding="utf-8")
    print(meta["sha256"])


if __name__ == "__main__":
    if len(sys.argv) == 1:
        save(date(1959, 12, 27), date(2026, 1, 6), "daily", True)
    elif sys.argv[1:] == ["--minutes"]:
        for day in (date(1996,1,5), date(2008,12,26), date(1965,1,2)):
            save(day, day+timedelta(days=1), f"minute_{day}", False, minutes=True)
    elif len(sys.argv) == 2:
        day = date.fromisoformat(sys.argv[1])
        save(day - timedelta(days=1), day + timedelta(days=2), f"fine_{day}", False)
    else:
        raise SystemExit("usage: python get_ranges.py [YYYY-MM-DD | --minutes]")
