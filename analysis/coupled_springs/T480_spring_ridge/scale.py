"""T480D. Factorial follow-up. No choice of parameters from outputs."""
from argparse import ArgumentParser
from pathlib import Path
import itertools,json,math,sys,time
from plan import ROOT,PREV,save,read,sha
from measure import measure,solve,SPECS
def inputs(out):
    return [ROOT/'T480D_SCALE_PLAN.md',ROOT/'scale.py',ROOT/'measure.py',out/'scale_plan.csv']
def grid(out):
    records=[]
    for n,p in itertools.product((4,5,6,7,9,10,11,12),(13,17)):
        case=f'N{n:02}P{p}'
        for code in ('W','P','M','PM'):
            beta=.4/n if 'M' in code else .05
            ratio=(.8 if 'P' in code else .1*n)*math.sqrt(.05+1/3)
            width=ratio/(n*math.sqrt(beta+1/3))
            records.append(dict(case=case,turns=n,pitch=p,code=code,load_fraction=beta,
                    smoothing=width,sigma_tau=ratio,cap_in_turns=beta*n,target_delay_tau=0,window_tau=.1))
    save(out/'scale_plan.csv',records)
    with (out/'scale_manifest.json').open('x',encoding='utf8') as f:
        json.dump({p.name:sha(p) for p in inputs(out)},f,indent=2)
    print(len(records),'input rows frozen')
def run(out,mesh,subset):
    assert json.loads((out/'scale_manifest.json').read_text())=={p.name:sha(p) for p in inputs(out)}
    records=read(out/'scale_plan.csv')
    groups=sorted({r['case'] for r in records})
    if subset:
        assert set(subset)<=set(groups)
        groups=sorted(set(subset))
    modes,steps=SPECS[mesh]
    start=time.perf_counter()
    results=[]
    for ix,g in enumerate(groups,1):
        m=None
        last=None
        for spec in records:
            if spec['case']!=g:
                continue
            load=float(spec['load_fraction'])
            if load!=last:
                m=solve(int(spec['turns']),int(spec['pitch']),load,mesh,modes)
                last=load
            # The code passed into measure supplies display metadata only.
            # Use the exact fractional end mass of the solved modes in outputs.
            for row in measure(g+'M000',m,float(spec['smoothing']),steps,None):
                row.update(case=g,load=100*load,code=spec['code'],
                    sigma_tau=float(spec['sigma_tau']),cap_in_turns=float(spec['cap_in_turns']))
                results.append(row)
        if ix%4==0 or ix==len(groups):
            print(mesh,ix,'of',len(groups),'elapsed',round(time.perf_counter()-start,1),flush=True)
    save(out/f'scale{mesh}.csv',results)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('stage',nargs='+')
    p.add_argument('--settings',nargs='+')
    args=p.parse_args()
    for phase in args.stage:
        if phase=='plan':
            grid(args.out)
        else:
            run(args.out,int(phase),args.settings)
