"""Prediction and observation stages for the T479C follow-up."""
from pathlib import Path
from argparse import ArgumentParser
from itertools import product
import csv, json
from predict import digest,ROOT
from power import solve,Trace,trough,inspect,peak,SPECS,Table

def main(out,mode):
    f=out/'width_forecasts.csv'
    manifest=out/'width_manifest.json'
    if mode=='predict':
        table=Table(f)
        for n,p,cap in product([5,6,11],[10,20],[.05,.5]):
            table.add(dict(case=f'N{n:02d}P{p}M{round(cap*100):03d}',turns=n,pitch=p,mass_ratio=cap,
                           half=2*(n//2)+1,lower=.45 if cap<.1 else .70,upper=.55 if cap<.1 else None))
        table.close()
        files=[ROOT/name for name in ['T479C_PROTOCOL_v1.md','widths.py','mechanics.py','power.py','observe.py']]
        with manifest.open('x',encoding='utf8') as stream:
            json.dump({p.name:digest(p) for p in files+[f]},stream,indent=2)
        print('12 new settings frozen')
        return
    for name,h in json.loads(manifest.read_text()).items():
        assert digest((out if name==f.name else ROOT)/name)==h
    import numpy as np
    mesh=int(mode)
    table=Table(out/f'widths{mesh}.csv')
    count,steps=SPECS[mesh]
    with f.open(encoding='utf8') as stream:
        grid=list(csv.DictReader(stream))
    for r in grid:
        n,p,j,cap=int(r['turns']),int(r['pitch']),int(r['half']),float(r['mass_ratio'])
        m=solve(n,p,cap,mesh,count)
        tr=Trace(m,.1,steps)
        end=trough(tr)
        ev=peak(tr,end,j,cap,steps)
        hyp=next(x for x in inspect(tr,end) if x['half']==j and x['offset_turn']==0)
        y=ev['peak_ms']*.001*tr.ref
        weights=m.tip[tr.k]*np.exp(-.5*(.1*tr.r)**2)/m.freq[tr.k]**2
        weights*=-.0001/(m.tip[tr.k]@weights)
        S=m.strain[:,:,tr.k]*weights
        e0=.5*((S.sum(axis=-1))**2).sum(axis=1)
        et=.5*((S@np.cos(tr.r*y))**2).sum(axis=1)
        loc=j*mesh//2
        for a,b in ((1,4),(1,3),(1,2),(2,3),(3,4)):
            length=a*mesh//b
            A,B=slice(loc-length,loc),slice(loc,loc+length)
            assert a*mesh%b==0 and A.start>=0 and B.stop<=len(e0)
            first,second=et[A].sum()/e0[A].sum(),et[B].sum()/e0[B].sum()
            if b==2:
                assert abs(2*first-ev['peak_first'])<1e-8 and abs(2*second-ev['peak_second'])<1e-8
            table.add(dict(**r,**ev,empty_spring=hyp['empty_spring'],empty_coil=hyp['empty_coil'],
                           piece_turns=a/b,initial1_J=e0[A].sum(),initial2_J=e0[B].sum(),
                           now1_J=et[A].sum(),now2_J=et[B].sum(),first_fraction=first,
                           second_fraction=second,ratio=first/second))
    table.close()
    print(mesh,'complete',flush=True)

if __name__=='__main__':
    ap=ArgumentParser()
    ap.add_argument('output',type=Path)
    ap.add_argument('stage',nargs='+')
    args=ap.parse_args()
    for mode in args.stage:
        main(args.output,mode)
