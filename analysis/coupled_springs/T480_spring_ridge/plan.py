"""Write the location of each proposed observation and timing rule without solving the motion."""
from pathlib import Path
import argparse,csv,hashlib,itertools,json

ROOT=Path(__file__).resolve().parent
PREV=ROOT.parent/'T479_coil_grandchild'
PROTOCOL=ROOT/'T480_PROTOCOL_v1.md'

def read(p):
    with p.open('r',encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))

def save(path,rows):
    with path.open('x',encoding='utf8',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader()
        out.writerows(rows)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def inputs(out):
    return [PROTOCOL,ROOT/'plan.py',out/'predictions.csv',PREV/'mechanics.py',PREV/'observe.py']

def verify(out):
    assert {p.name:sha(p) for p in inputs(out)}==json.loads((out/'plan.json').read_text())
    return read(out/'predictions.csv')

def plan(out):
    seen=set()
    for name in ('forecasts.csv','power_forecasts.csv','width_forecasts.csv'):
        seen.update(r['case'] for r in read(PREV/'results'/name))
    rows=[]
    for n,p,m in itertools.product((4,6,8,10,12),(12,18),(0,5,15,50)):
        key=f'N{n:02}P{p}M{m:03}'
        assert key not in seen
        for i in range(1,n):
            rows.append(dict(case=key,turns=n,pitch=p,load=m,group='replication' if m==5 else 'transfer',
                coil=i,target_half=2*i+1,central=int(i==n//2),delay_tau=0,window_tau=.1,
                target_fraction=.01,ridge=1,ridge_band=.1))
    out.mkdir(exist_ok=False)
    save(out/'predictions.csv',rows)
    (out/'plan.json').write_text(json.dumps({p.name:sha(p) for p in inputs(out)},indent=2)+'\n',encoding='utf8')
    print(len(verify(out)),'pairs',len({r['case'] for r in rows}),'fresh cases')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    plan(p.parse_args().out)
