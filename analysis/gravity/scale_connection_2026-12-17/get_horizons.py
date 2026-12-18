"""Optional public data retrieval. The offline test never calls this file."""
import csv
import hashlib
import io
import json
from pathlib import Path
from urllib.parse import urlencode, quote
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent

def fetch(target, name, year=2025, centre='Earth (399)', detail=False):
    from datetime import date
    ref = '399' if centre=='Earth (399)' else '599'
    count = 4 * (date(year+1,1,1)-date(year,1,1)).days
    jd = 2460676.5 + (date(year,1,1)-date(2025,1,1)).days
    settings = dict(format="json", COMMAND=str(target), OBJ_DATA="NO",
                    MAKE_EPHEM="YES", EPHEM_TYPE="VECTORS", CENTER=f"'500@{ref}'",
                    START_TIME=f"'{year}-01-01'", STOP_TIME=f"'{year+1}-01-01'", STEP_SIZE="'6 h'",
                    REF_PLANE="FRAME", REF_SYSTEM="ICRF", TIME_TYPE="TDB",
                    OUT_UNITS="KM-S", VEC_TABLE="2", VEC_CORR="NONE", CSV_FORMAT="YES")
    if detail:
        settings.update(START_TIME="'2025-06-29 12:00'", STOP_TIME="'2025-06-29 18:00'", STEP_SIZE="'15 m'")
        count=24
        jd+=(date(2025,6,29)-date(2025,1,1)).days+0.5
    url = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urlencode(settings, quote_via=quote)
    print(url, flush=True)
    with urlopen(url, timeout=45) as response:
        page = json.load(response)
    block = page['result']
    if '$$SOE' not in block:
        raise ValueError(block[:450])
    header, rest = block.split('$$SOE')
    body = rest.split('$$EOE')[0].strip()
    assert centre in header and f'{name} ({target})' in header
    assert 'KM-S' in header and 'ICRF' in header
    columns = io.StringIO()
    out = csv.writer(columns, lineterminator='\n')
    out.writerow('jd_tdb x_km y_km z_km vx_km_s vy_km_s vz_km_s'.split())
    for i, row in enumerate(csv.reader(body.splitlines(), skipinitialspace=True)):
        assert abs(float(row[0]) - jd - i / (96 if detail else 4)) < 2e-9
        out.writerow([row[0].strip()] + [x.strip() for x in row[2:8]])
    assert i == count
    content = columns.getvalue().encode('ascii')
    source = dict(url=url, signature=page['signature'], headers=header.strip().splitlines(),
                  sha256=hashlib.sha256(content).hexdigest(), epochs=i+1)
    print(name, i+1, source['sha256'])
    return content, source

def collect(dest,year,centre,targets,detail=False):
    data = {name.lower(): fetch(t,name,year,centre,detail) for t, name in targets}
    dest.mkdir(exist_ok=True)
    for name,(contents,source) in data.items():
        path = dest / (name+'.csv')
        if path.exists() and path.read_bytes()!=contents:
            raise ValueError(f'Refusing to replace archived states in {path}')
        if not path.exists():
            path.write_bytes(contents)
    info = dest / 'horizons.json'
    if not info.exists():
        info.write_text(json.dumps({k:x[1] for k,x in data.items()},indent=2)+'\n',encoding='utf-8')

if __name__ == '__main__':
    import sys
    if sys.argv[1:]==['challenge']:
        collect(HERE/'data'/'earth2016',2016,'Earth (399)',[(301,'Moon'),(10,'Sun')])
        collect(HERE/'data'/'jupiter2025',2025,'Jupiter (599)',
                [(504,'Callisto'),(10,'Sun'),(501,'Io'),(502,'Europa'),(503,'Ganymede')])
    elif sys.argv[1:]==['miss']:
        collect(HERE/'data'/'june29',2025,'Jupiter (599)',
                [(504,'Callisto'),(10,'Sun'),(501,'Io'),(502,'Europa'),(503,'Ganymede')],detail=True)
    elif len(sys.argv)==1:
        collect(HERE/'data',2025,'Earth (399)',[(301,'Moon'),(10,'Sun')])
    else:
        raise SystemExit('usage: python get_horizons.py [challenge|miss]')
