"""Investigate one 0.10 boundary in the smoother preparation without rescoring it."""
import argparse,json
from pathlib import Path
from measure import measure,solve

def limit(out):
    m=solve(8,18,.5,256,128)
    row=measure('N08P18M050',m,.30,16384,None)[2]
    values=dict(case=row['case'],coil=row['coil'],width=.3,mesh=256,modes=128,
                delay=row['H']-row['V'],energy_err=row['energy_err'],force_err=row['force_err'])
    print(values)
    (out/'boundary256.json').write_text(json.dumps(values,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    limit(p.parse_args().out)
