"""Recheck forecast hashes, recorded observations and numerical stability."""
from predict import locked
from model import OLD, ROOT, read, sha, grid
from scores import by, keyed, compare_mesh
from argparse import ArgumentParser
from pathlib import Path
from statistics import mean
import json

def recount(out):
    plan=locked(out)
    cases=set((n,p,round(load,5)) for _,n,p,load in grid())
    anchors=read(OLD/'primary_centres.csv')+read(OLD/'smooth_centres.csv')
    old=set((int(float(r['turns'])),int(float(r['pitch'])),round(float(r['load'])/100,5)) for r in anchors)
    assert len(old)==len(cases)==40 and not old.intersection(cases)
    report=dict(disjoint_cases=len(cases),forecasts=len(plan))
    assert len(plan)==len(keyed(plan))==200
    for mesh in (48,96):
        method=json.loads((out/f'method{mesh}.json').read_text())
        assert method['code']==sha(ROOT/'release.py')
        runs=read(out/f'runs{mesh}.csv')
        assert len(runs)==200
        err=max(abs(float(r['energy_error'])) for r in runs)
        assert err<1.e-5
        report[f'max_energy_error_{mesh}']=err
        assert all(abs(float(r['tip_extension_um'])-100)<1e-7 for r in runs)
    replay=read(out/'replay.csv')
    assert len(replay)==8
    report['max_archived_x_difference']=max(float(r['x_error']) for r in replay)
    assert report['max_archived_x_difference']<1e-6
    def index(m):
        return {(r['case'],r['s'],r['join']):r for r in read(out/f'joins{m}.csv')}
    lo,hi=index(48),index(96)
    assert len(lo)==len(hi)==1400 and lo.keys()==hi.keys()
    assert all(bool(v['exchange_x'])==bool(lo[k]['exchange_x']) for k,v in hi.items())
    assert not compare_mesh(out,48,96)
    report['events_found']=sum(bool(r['exchange_x']) for r in hi.values())
    report['max_any_x_difference']=max(abs(float(v['exchange_x'])-float(lo[k]['exchange_x']))
                                      for k,v in hi.items() if v['exchange_x'])
    centres=keyed(v for v in hi.values() if v['offset']=='0')
    assert len(centres)==200 and all(r['exchange_x'] and float(r['rate_uW'])>0 for r in centres.values())
    report['multiple_central_exchanges']=sum(int(v['crossings'])>1 for v in centres.values())
    report['strongest_is_first']=sum(v['exchange_x']==v['first_x'] for v in centres.values())
    report['max_central_x_difference']=max(abs(float(v['exchange_x'])-float(lo[k]['exchange_x']))
                                          for k,v in hi.items() if v['offset']=='0')
    def shifts(data):
        return {r[0]['case']:float(r[-1]['exchange_x'])-float(r[0]['exchange_x'])
             for r in by([v for v in data.values() if v['offset']=='0'],'case').values()}
    a,b=shifts(lo),shifts(hi)
    report['max_change_difference']=max(abs(a[k]-b[k]) for k in a)
    report['max_chain_difference']=max(abs(float(r['chain'])-float(r['chain64'])) for r in plan)
    shapes=by(read(out/'starting_shapes.csv'),'case')
    residuals=[]
    for p in plan:
        name,s=p['case'],p['s']
        parts=[r for r in shapes[name] if r['s']==s]
        n=int(p['turns'])
        assert len(parts)==n and abs(sum(float(q['extension_um']) for q in parts)-100)<1e-7
        total=sum(float(q['U0_uJ']) for q in parts)
        calc=2*sum(float(q['U0_uJ']) for q in parts[n//2:])/total
        assert abs(calc-float(p['geometry']))<1e-9
        r=centres[name,s]
        residuals.append(abs(float(r['exchange_x'])-calc-float(r['still_behind'])+float(r['lost_ahead'])))
    report['max_accounting_gap']=max(residuals)
    assert max(residuals)<1e-7
    changes=read(out/'change_scores.csv')
    assert len(changes)==40 and all(abs(float(r['actual'])-b[r['case']])<1e-9 for r in changes)
    q=json.loads((out/'results.json').read_text())
    for k in ('uniform','geometry','history','chain','chain64'):
        err=mean(abs(b[r['case']]-float(r[k])) for r in changes)
        assert abs(err-q['predictions']['change'][k]['mae'])<1e-10
    levels=read(out/'levels96.csv')
    assert len(levels)==1800 and all(r['time_ms'] for r in levels)
    data=read(out/'exploratory.csv')
    assert len(data)==200
    for k in ('outer','strict'):
        label='balance_'+k
        assert sum(int(r['fixed_'+label]) for r in data)==q['gradient']['all'][label]
    # A lower-resolution readout from saved rates, no eigensolver or root finder.
    errors=[]
    for s,g in by(read(out/'example_paths.csv'),'s').items():
        assert len(g)==513
        events=[]
        for r,t in zip(g,g[1:]):
            left,right=[float(z['near_uW'])-float(z['far_uW']) for z in (r,t)]
            if left>0>=right:
                u=left/(left-right)
                def line(k):
                    return (1-u)*float(r[k])+u*float(t[k])
                if line('near_uW')>0:
                    events.append((line('near_uW'),line('whole')))
        x=max(events)[1]
        errors.append(abs(x-float(centres['N08P11R100',s]['exchange_x'])))
    assert len(errors)==5 and max(errors)<.005
    report['max_sampled_trace_error']=max(errors)
    return report

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    out=p.parse_args().out
    report=recount(out)
    f=out/'audit.json'
    if f.is_file():
        assert json.loads(f.read_text())==report
    else:
        f.write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(report)
