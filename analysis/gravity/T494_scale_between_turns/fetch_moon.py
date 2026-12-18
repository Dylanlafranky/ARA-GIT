"""Optional public JPL vector downloads for the original three lunar windows."""
import csv
from datetime import datetime,timedelta
import gzip
import hashlib
import json
import time
from urllib.parse import quote,urlencode
from urllib.request import urlopen

from rosetta import NEW

DATES=("1965-01-02","1996-01-05","2008-12-26")


def fetch(day, target, centre):
    name="Moon"+day[:4]+("_Earth" if target==399 else "")
    dst=NEW/(name+".json.gz")
    manifest=NEW/(name+".json")
    if dst.exists() and manifest.exists():
        assert hashlib.sha256(gzip.decompress(dst.read_bytes())).hexdigest()==json.loads(manifest.read_text())["sha256"]
        return
    mid=datetime.fromisoformat(day+" 12:00")
    start,end=mid-timedelta(days=3),mid+timedelta(days=3)
    args=dict(format="json",COMMAND=str(target),CENTER=f"'500@{centre}'",OBJ_DATA="NO",MAKE_EPHEM="YES",
              START_TIME=f"'{start:%Y-%m-%d %H:%M}'",STOP_TIME=f"'{end:%Y-%m-%d %H:%M}'",
              STEP_SIZE="'10 min'",TIME_TYPE="TDB",REF_PLANE="FRAME",REF_SYSTEM="ICRF",
              EPHEM_TYPE="VECTORS",OUT_UNITS="KM-S",VEC_TABLE="2",VEC_CORR="NONE",CSV_FORMAT="YES")
    url="https://ssd.jpl.nasa.gov/api/horizons.api?"+urlencode(args,quote_via=quote)
    with urlopen(url,timeout=90) as f:
        data=f.read()
    block=json.loads(data)["result"]
    header,raw=block.split("$$SOE")
    assert all(key in header for key in (f"({target})",f"({centre})","ICRF","TDB","KM-S"))
    table=list(csv.reader(raw.split("$$EOE")[0].strip().splitlines()))
    assert len(table)==865
    jd=2451545+(start-datetime(2000,1,1,12)).total_seconds()/86400
    assert max(abs(float(row[0])-(jd+j/144)) for j,row in enumerate(table))<2e-9
    record=dict(url=url,sha256=hashlib.sha256(data).hexdigest(),start_tdb=str(start),step_seconds=600,
                rows=len(table),target=target,center=centre,header=header.strip().splitlines())
    with dst.open("xb") as f:
        f.write(gzip.compress(data,mtime=0))
    with manifest.open("x",encoding="utf8") as f:
        f.write(json.dumps(record,indent=2)+"\n")
    print(name,len(table),flush=True)
    time.sleep(1)


if __name__=="__main__":
    NEW.mkdir(exist_ok=True)
    for day in DATES:
        fetch(day,301,399)
        fetch(day,399,10)

