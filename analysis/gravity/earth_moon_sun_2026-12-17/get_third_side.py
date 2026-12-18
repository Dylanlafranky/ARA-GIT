"""Optional retrieval of geometric Sun–Moon distances for the three comparison windows."""
from datetime import date, datetime, timedelta
from hashlib import sha256
import json
from get_ranges import read_body, DEST


def save_range(start, stop, dt, stem):
    step = {"10 m":timedelta(minutes=10), "1 h":timedelta(hours=1)}[dt]
    jd0 = 2451544.5 + (start-date(2000,1,1)).days
    zero = datetime.combine(start,datetime.min.time())
    data, meta = read_body(10, start, stop, dt, center=301)
    assert len(data) == (stop-start)//step+1
    lines = ["tdb,sun_moon_km"]
    for i,(jd,km,_) in enumerate(data):
        assert abs(jd-jd0-i*step/timedelta(days=1)) < 2e-9
        assert 146000000 < km < 153000000
        lines.append(f"{(zero+i*step).isoformat(timespec='minutes')},{km}")
    raw = ("\n".join(lines)+"\n").encode("ascii")
    meta.update(rows=len(data),sha256=sha256(raw).hexdigest())
    path = DEST / f"third_{stem}.csv"
    if path.exists():
        if path.read_bytes().replace(b"\r\n",b"\n")!=raw:
            raise ValueError("Saved table differs. Keep original.")
    else:
        path.write_bytes(raw)
    if not path.with_suffix(".json").exists():
        path.with_suffix(".json").write_text(json.dumps(meta,indent=2)+"\n",encoding="utf8")


if __name__ == "__main__":
    for day in (date(1996,1,5),date(1965,1,2),date(2008,12,27)):
        save_range(day-timedelta(days=1),day+timedelta(days=2),"10 m",day)
    save_range(date(1996,1,1), date(1997,1,1), "1 h", "1996_hourly")
