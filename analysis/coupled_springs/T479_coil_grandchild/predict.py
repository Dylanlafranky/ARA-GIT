"""T479 input-only predictions. Run before simulate.py. No solver imports."""
from pathlib import Path
from itertools import product
from hashlib import sha256
import argparse, csv, json, math

ROOT = Path(__file__).resolve().parent
PLAN = ROOT / 'T479_PROTOCOL_v1.md'
PHI_X = 2 / ((1 + math.sqrt(5)) / 2)**2
def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def predictions():
    for n, pitch, cap in product((2,3,4,5,6,8,12), (10,20), (0,0.15,1)):
        case = f"N{n:02d}P{pitch}M{round(100*cap):03d}"
        j = 2*(n//2)+1
        yield dict(case=case, turns=n, pitch_mm=pitch, mass_ratio=cap,
                   half=j, coil=(j+1)//2, quarter=0.75, phi=PHI_X, midpoint=1.,
                   front=2-(j-0.01)/n, synchronous=.02, front_zero=2-j/n,
                   front_coil=.01+1, broad=.10, narrow=.005)

def verify(out):
    hashes = json.loads((out/'forecast_manifest.json').read_text())
    for p in (PLAN, ROOT / 'predict.py', out/'forecasts.csv'):
        if hashes[p.name] != digest(p):
            raise ValueError('Changed input ' + p.name)
    with (out/'forecasts.csv').open(encoding='utf8') as f:
        return list(csv.DictReader(f))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('output',type=Path)
    out=ap.parse_args().output
    out.mkdir(parents=True,exist_ok=False)
    rows=list(predictions())
    table=out/'forecasts.csv'
    with table.open('x',encoding='utf8',newline='') as f:
        csvout=csv.DictWriter(f,fieldnames=list(rows[0]))
        csvout.writeheader()
        csvout.writerows(rows)
    hashes={p.name:digest(p) for p in [PLAN, Path(__file__),table]}
    (out/'forecast_manifest.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf8')
    print(len(verify(out)), 'settings written.',hashes)
