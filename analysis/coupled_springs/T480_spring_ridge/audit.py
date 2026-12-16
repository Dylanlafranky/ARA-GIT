"""Check outputs from physical samples, table arithmetic and the two frozen manifests."""
import json, math, csv
from pathlib import Path
from argparse import ArgumentParser
from statistics import median
from collections import defaultdict
from plan import sha,ROOT,verify,read

def counts(path):
    a=read(path)
    assert len(a)==280 and len({r['case'] for r in a})==40
    n=nv=nh=nc=nr=nw=0
    for r in a:
        v,h=r['V'],r['H']
        nv+=bool(v)
        nh+=bool(h)
        if h and v:
            nc+=1
            d=(float(h)-float(v))*float(r['tau_ms'])
            n+=abs(d)<=float(r['tau_ms'])/10
            assert abs(float(r['delay_ms'])-d)<1e-9
        if r['central']=='1.0':
            nr+=r['B_spring']!='' and .9<=float(r['B_spring'])<=1.1
        if r['alert'] and h:
            nw+=0<float(h)-float(r['alert'])<=.1
    return dict(speed_peaks=nv,half_events=nh,observable=nc,matched=n,centre_hits=nr,warnings=nw)

def check_paths(out):
    trace=defaultdict(list)
    for row in read(out/'centre_paths.csv'):
        trace[row['case']].append({k:float(x) for k,x in row.items() if k!='case'})
    assert len(trace)==9
    target={r['case']:r for r in read(out/'primary_centres.csv')}
    target.update({r['case']:r for r in read(out/'calibration.csv') if float(r['central'])==1})
    # Independent interpolation on the exported time series, with no modal calls.
    peaks=[]
    for case,path in trace.items():
        assert len(path)==513
        def crossings(fn):
            found=[]
            for p,q in zip(path,path[1:]):
                u,v=fn(p),fn(q)
                if u>0>=v:
                    found.append({k:p[k]+(q[k]-p[k])*u/(u-v) for k in p})
            return found
        ridge=crossings(lambda s:s['spring']-1)[0]
        exchange=crossings(lambda s:s['rate_i_uW']-s['rate_next_uW'])
        best=max(exchange,key=lambda z:z['rate_i_uW'])
        assert best['rate_i_uW']>0
        row=target[case]
        half=crossings(lambda s:s['half_retained']-.01)
        assert bool(half)==bool(row['H'])
        peak=max(path,key=lambda s:s['speed_i_mm_s'])
        if row['V']:
            assert abs(peak['t_tau']-float(row['V']))<.02
        else:
            assert peak is path[-1]
        peaks.append(dict(case=case,exchange_x_error=abs(best['spring']-float(row['B_spring'])),
                          exchange_time_error=abs(best['t_tau']-float(row['B'])),
                          ridge_time_error=abs(ridge['t_tau']-float(row['ridge_tau'])),
                          half_time_error=abs(half[0]['t_tau']-float(row['H'])) if half else 0.))
    assert max(max(v for k,v in p.items() if k!='case') for p in peaks)<.005
    return peaks

def main(out):
    verify(out)
    for name,expected in json.loads((out/'scale_manifest.json').read_text()).items():
        assert sha((out if name.endswith('.csv') else ROOT)/name)==expected
    report={'primary':counts(out/'primary.csv'),'smooth':counts(out/'smooth.csv')}
    for dataset in ('primary','smooth'):
        q=json.loads((out/'summary.json').read_text())[dataset]['all']
        assert q['match']['hits']==report[dataset]['matched']
        assert q['warning']['hits']==report[dataset]['warnings']
        assert q['centres']['B_spring_ridge']['hits']==report[dataset]['centre_hits']
    report['sample_checks']=check_paths(out)
    report['worst']={}
    for mesh in (48,96,192):
        assert json.loads((out/f'mesh{mesh}.json').read_text())['code']==sha(ROOT/'measure.py')
        for name in ('scale','mesh'):
            allr=read(out/f'{name}{mesh}.csv')
            x=max(float(r['energy_err']) for r in allr)
            y=max(float(r['force_err']) for r in allr)
            assert max(x,y)<1.e-5
            report['worst'][name+str(mesh)]={'energy':x,'force':y}
    scale=read(out/'scale_pairs.csv')
    assert len(scale)==448 and len({r['case'] for r in scale})==16
    results={}
    for code in ('W','P','M','PM'):
        eligible=[]
        hits=0
        for r in scale:
            if r['code']!=code:
                continue
            N=int(float(r['turns']))
            b=float(r['load'])/100
            sigma=N*math.sqrt(b+1/3)*float(r['width'])
            assert abs(sigma-(.8 if 'P' in code else N*.1)*math.sqrt(.05+1/3))<1e-10
            assert abs(N*b-(.4 if 'M' in code else N*.05))<1.e-10
            if r['H'] and r['V']:
                d=abs(float(r['V'])-float(r['H']))
                eligible.append(d)
                hits+=d<=.10
        results[code]=dict(observed=len(eligible),hits=hits,median_abs_delay=median(eligible))
        assert hits==sum(int(r[code]) for r in read(out/'scale_comparison.csv'))
    report['scale']=results
    report['status']='passed'
    (out/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(report['status'],report['primary'],report['scale'])

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    main(p.parse_args().out)
