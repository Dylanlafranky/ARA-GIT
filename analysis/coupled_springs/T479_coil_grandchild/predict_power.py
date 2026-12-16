"""Additional predictions on new settings after the original grid."""
from pathlib import Path
from argparse import ArgumentParser
from itertools import product
import csv, json
from predict import ROOT, PHI_X, digest
def create(out):
    files=[ROOT/'T479B_PROTOCOL_v1.md',ROOT/'predict_power.py',ROOT/'mechanics.py',ROOT/'observe.py']
    dest=out/'power_forecasts.csv'
    with dest.open('x',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow('case turns pitch_mm mass_ratio half quarter phi'.split())
        for n,m in product([4,7,8,9,10,12],[0,.05,.5]):
            w.writerow([f'N{n:02d}P15M{round(m*100):03d}',n,15,m,2*(n//2)+1,.75,PHI_X])
    with (out/'power_manifest.json').open('x',encoding='utf8') as f:
        json.dump({p.name:digest(p) for p in files+[dest]},f,indent=2)
def read_power(out):
    for name,h in json.loads((out/'power_manifest.json').read_text()).items():
        assert digest((out if name.endswith('.csv') else ROOT)/name)==h
    with (out/'power_forecasts.csv').open(encoding='utf8') as f:
        return list(csv.DictReader(f))
if __name__=='__main__':
    ap=ArgumentParser()
    ap.add_argument('output',type=Path)
    out=ap.parse_args().output
    create(out)
    print(len(read_power(out)),'new power predictions')
