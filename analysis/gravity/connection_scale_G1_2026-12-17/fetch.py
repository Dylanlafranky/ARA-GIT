"""Optional retrieval of the historical JPL Horizons tables. Run once in an empty data folder."""
import csv
import gzip
import io
import json
import hashlib
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlencode
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
MISSIONS = [('Mercury', -236, 199), ('Mars', -41, 499)]


def collect(planet, craft, center, year, month, dest):
    jd0 = 2451544.5 + (date(year,month,1)-date(2000,1,1)).days
    settings = dict(format="json", COMMAND=str(craft), OBJ_DATA="NO",
                    MAKE_EPHEM="YES", EPHEM_TYPE="VECTORS", CENTER=f"'500@{center}'",
                    START_TIME=f"'{year}-{month:02d}-01'", STOP_TIME=f"'{year}-{month:02d}-03'", STEP_SIZE="'17280'",
                    REF_PLANE="FRAME", REF_SYSTEM="ICRF", TIME_TYPE="TDB",
                    OUT_UNITS="KM-S", VEC_TABLE="2", VEC_CORR="NONE", CSV_FORMAT="YES")
    url = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urlencode(settings, quote_via=quote)
    print(url, flush=True)
    with urlopen(url, timeout=90) as response:
        page = json.load(response)
    block = page.get('result', '')
    if '$$SOE' not in block:
        raise ValueError(page.get('error', block[:560]))
    header, rest = block.split('$$SOE')
    body = rest.split('$$EOE')[0].strip()
    print(header[:810])
    assert f'{planet} ({center})' in header and f'({craft})' in header
    if craft == -202:
        assert 'MAVEN' in header.upper()
    assert 'KM-S' in header and 'ICRF' in header
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator='\n')
    out.writerow('jd_tdb x_km y_km z_km vx_km_s vy_km_s vz_km_s'.split())
    for i, row in enumerate(csv.reader(body.splitlines(), skipinitialspace=True)):
        assert abs(float(row[0]) - jd0 - i / 8640) < 2e-9
        out.writerow([row[0].strip()] + [x.strip() for x in row[2:8]])
    assert i == 17280
    content = buf.getvalue().encode('ascii')
    digest = hashlib.sha256(content).hexdigest()
    print(planet, i+1, digest)
    vectorfile = dest / (planet + '.csv.gz')
    if vectorfile.exists():
        if gzip.decompress(vectorfile.read_bytes()) != content:
            raise ValueError('Existing source differs, preserve the first copy.')
    else:
        vectorfile.write_bytes(gzip.compress(content, mtime=0))
    meta = dest / (planet + '.json')
    record = dict(url=url, signature=page['signature'], header=header.strip().splitlines(),
                  sha256=digest, epochs=i+1)
    if not meta.exists():
        meta.write_text(json.dumps(record, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    if sys.argv[1:] not in [[],['july'],['maven']]:
        raise SystemExit("usage: python fetch.py [july|maven]")
    runs = {'june':(2014,6,DATA,MISSIONS), 'july':(2014,7,DATA/'july',MISSIONS),
            'maven':(2016,6,DATA/'maven',[('Mars',-202,499)])}
    year,month,dest,missions = runs[sys.argv[1] if len(sys.argv)>1 else 'june']
    dest.mkdir(exist_ok=True,parents=True)
    for args in missions:
        collect(*args,year,month,dest)
