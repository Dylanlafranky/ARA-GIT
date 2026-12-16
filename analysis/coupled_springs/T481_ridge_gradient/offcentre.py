"""Exploratory diagnostics after the planned scores, using the unchanged model."""
from predict import locked
from model import grid, helix, Initial, Release, SPECS, WIDTHS, read, write
from release import local
from scores import by, keyed, complete_increase
from argparse import ArgumentParser
from pathlib import Path
from statistics import mean
import json

def explore(out):
    forecasts=keyed(locked(out))
    central=keyed(read(out/'central_scores.csv'))
    records=[]
    for k,(case,n,pitch,load) in enumerate(grid(),1):
        b=helix(n,pitch,load,96)
        for w in WIDTHS:
            a=Initial(b,w/100)
            pulse=Release(a,SPECS[96][1])
            key=case,str(w/100)
            observed=central[key]
            half_x=2*pulse.at(.5*pulse.stop)[0].sum()
            ridge_ms=1000*pulse.passage(1.)/a.ref
            row=dict(case=case,s=w/100,exchange_x=observed['exchange_x'],exchange_ms=observed['exchange_ms'],
                     halfway_x=half_x,halfway_ms=500*pulse.stop/a.ref,ridge_ms=ridge_ms)
            centres=dict(fixed=1.,predicted=float(forecasts[key]['geometry']))
            for name,c in centres.items():
                row[name]=c
                vals=[]
                for i in range(4,-5,-1):
                    x=c+i/10
                    t=pulse.passage(x)
                    assert t is not None
                    u,r=pulse.at(t)
                    assert abs(2*u.sum()-x)<1.e-5
                    v=local(a,u,r)
                    vals.append((v['balance'],max(0,min(v['near_uW'],v['far_uW'])),
                               v['near_uW']+v['far_uW']))
                for m,series in zip(('balance','weaker_rate','combined_rate'),zip(*vals)):
                    field=name+'_'+m
                    for label,j in (('before',0),('at',4),('after',8)):
                        row[field+'_'+label]=series[j]
                    row[field+'_outer']=int(series[4]>max(series[0],series[8]))
                    row[field+'_strict']=int(complete_increase(series[:5]) and complete_increase(series[4:][::-1]))
            records.append(row)
        if k%10==0:
            print(k,flush=True)
    write(out/'exploratory.csv',records)
    results={}
    for s,g in list(by(records,'s').items())+[('all',records)]:
        result={k:sum(r[k] for r in g) for k in g[0] if k.endswith(('_outer','_strict'))}
        for key in ('exchange','halfway'):
            result[key+'_within_10']=sum(abs(float(r[key+'_x'])-1)<=.1 for r in g)
            result[key+'_time_mae_ms']=mean(abs(float(r[key+'_ms'])-r['ridge_ms']) for r in g)
        results[str(s)]=result
    with (out/'exploratory.json').open('x') as f:
        json.dump(results,f,indent=2)
        f.write('\n')
    print(results['all'])

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    explore(p.parse_args().out)
