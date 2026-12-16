"""Read the saved T480 observations. Keep calibration, standard and smooth runs separate."""
from argparse import ArgumentParser
from pathlib import Path
import json
from plan import save,verify,read
from metrics import load,by,score_row,report,SOURCE

def pack(rows):
    buckets={'all':rows,'replication':[r for r in rows if r['load']==5],
             'transfer':[r for r in rows if r['load']!=5]}
    for loadpct,group in by(rows,'load').items():
        buckets[f'end{loadpct:.0f}']=group
    return {k:report(g) for k,g in buckets.items()}

def full(out):
    plan=verify(out)
    allrows=[score_row(r) for r in load(out,96)]
    source=[r for r in allrows if r['case']==SOURCE]
    assert len(source)==7 and sum(r['match'] for r in source)==6
    save(out/'calibration.csv',source)
    q={}
    for s,label in ((.1,'primary'),(.3,'smooth')):
        rows=[r for r in allrows if r['case']!=SOURCE and r['width']==s]
        assert [(p['case'],int(p['coil'])) for p in plan]==[(r['case'],int(r['coil'])) for r in rows]
        save(out/(label+'.csv'),rows)
        centre=[r for r in rows if r['central']]
        def entry(r):
            keys=('case','turns','pitch','load','coil','tau_ms','V','H','delay_tau','match','warning',
                  'H_balance','H_next','H_spring','V_spring','ridge_tau','B','B_spring','B_pair','B_delay_tau',
                  'B_spring_ridge','first_spring','clock_x','half_time_x')
            values={k:r[k] for k in keys}
            for key in ('V','H','ridge_tau','B'):
                values[key+'_ms']=r[key]*r['tau_ms'] if r[key] is not None else None
            return values
        save(out/(label+'_centres.csv'),[entry(r) for r in centre])
        q[label]=pack(rows)
        print(label,'primary pairs',q[label]['all']['match'],'centre',q[label]['all']['centres']['B_spring_ridge'])
    with (out/'summary.json').open('x',encoding='utf8') as f:
        json.dump(q,f,indent=2,allow_nan=False)
        f.write('\n')

def scale_rows(out,mesh):
    data=read(out/f'scale{mesh}.csv')
    return [score_row({k:v if k in ('case','code') else (float(v) if v else None)
                       for k,v in r.items()}) for r in data]

def sensitivity(out,lo,hi):
    a={(r['case'],r['code'],r['coil']):r for r in scale_rows(out,lo)}
    flags=[]
    for r in scale_rows(out,hi):
        s=a[r['case'],r['code'],r['coil']]
        for k in ('match','V','H','B_spring'):
            if k=='B_spring' and not (r['central'] and r['turns']%2==0):
                continue
            ok=r[k]==s[k]
            if not ok and k!='match' and None not in (r[k],s[k]):
                ok=abs(r[k]-s[k])<(.005 if k=='B_spring' else .02)
            if not ok:
                flags.append(dict(case=r['case'],code=r['code'],coil=int(r['coil']),
                                  key=k,coarse=s[k],fine=r[k]))
    return flags

def follow(out):
    data=scale_rows(out,96)
    for r in data:
        # A central join exists only with an even turn count.
        r['central']=int(r['turns']%2==0 and r['central'])
    save(out/'scale_pairs.csv',data)
    groups=by(data)
    assert len(groups)==16 and len(data)==448
    tally=[]
    for key,rr in groups.items():
        record=dict(case=key,possible=len(rr)//4)
        for code,group in by(rr,'code').items():
            record[code]=sum(r['match'] for r in group)
            record[code+'_observed']=sum(r['delay_tau'] is not None for r in group)
        tally.append(record)
    save(out/'scale_comparison.csv',tally)
    q={k:report(rr) for k,rr in by(data,'code').items()}
    q['PM_beats_W']=sum(d['PM']>d['W'] for d in tally)
    q['P_beats_M']=sum(d['P']>d['M'] for d in tally)
    q['both_gate']=q['PM_beats_W']>=12 and q['PM']['match']['gate']
    q['smoothing_gate']=q['P_beats_M']>=12
    with (out/'scale_summary.json').open('x',encoding='utf8') as f:
        json.dump(q,f,indent=2,allow_nan=False)
        f.write('\n')
    for k in ('W','P','M','PM'):
        print(k,q[k]['match'],q[k]['available']['delay_tau'])
    print(q['PM_beats_W'],q['P_beats_M'])
    print('Scale flags',sensitivity(out,48,96))

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('parts',choices=['full','follow'],nargs='+')
    args=p.parse_args()
    if 'full' in args.parts:
        full(args.out)
    if 'follow' in args.parts:
        follow(args.out)
