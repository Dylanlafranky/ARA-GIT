"""T481: grade each prediction as written, including all available controls."""
from predict import locked
from model import read,write,OLD,WIDTHS
from statistics import mean,median
from collections import defaultdict
from pathlib import Path
from argparse import ArgumentParser
import json
MODELS=('uniform','geometry','history','chain','chain64')

def by(data,k):
    d=defaultdict(list)
    for r in data:
        d[r[k]].append(r)
    return d
def keyed(rows):
    return {(r['case'],r['s']):r for r in rows}
def stats(values):
    x=[float(v) for v in values if v is not None and v!='']
    return dict(n=len(x),min=min(x),max=max(x),mean=mean(x),median=median(x),
                mae=mean(map(abs,x)),median_abs=median(map(abs,x))) if x else dict(n=0)
def delta(r,f='exchange_x'):
    a,b=r[0][f],r[-1][f]
    return float(b)-float(a) if a not in ('',None) and b not in ('',None) else None
def sgn(d):
    if d is None: return None
    return int(d>.001)-int(d<-.001)
def complete_increase(values):
    return all(x is not None for x in values) and all(a<b for a,b in zip(values,values[1:]))

def compare_mesh(out,coarse,fine):
    def grid(m):
        return keyed(r for r in read(out/f'joins{m}.csv') if r['offset']=='0')
    lo,hi=grid(coarse),grid(fine)
    plan=keyed(locked(out))
    flags=[]
    for key,q in hi.items():
        a,b=lo[key]['exchange_x'],q['exchange_x']
        if bool(a)!=bool(b) or (a and abs(float(a)-float(b))>.005):
            flags.append((key[0],key[1],a,b))
    for name,g in by(hi.values(),'case').items():
        d1=delta([lo[name,r['s']] for r in g])
        d2=delta(g)
        predicted=delta([plan[name,r['s']] for r in g],'geometry')
        if sgn(d1)!=sgn(d2) or (d1 is not None and d2 is not None and
            (abs(d1-d2)>.005 or ((abs(predicted-d1)<=.05)!=(abs(predicted-d2)<=.05)))):
            flags.append((name,'change',d1,d2))
    return flags

def estimates(out):
    centre=keyed(r for r in read(out/'joins96.csv') if r['offset']=='0')
    events=[]
    for r in locked(out):
        q=centre[r['case'],r['s']]
        x=float(q['exchange_x']) if q['exchange_x'] else None
        row={**r,**q,'d':x-1 if x is not None else None}
        for k in MODELS:
            row[k+'_error']=float(r[k])-x if r[k] and x is not None else None
        events.append(row)
    write(out/'central_scores.csv',events)
    changes=[]
    for name,g in by(events,'case').items():
        assert [round(100*float(r['s'])) for r in g]==list(WIDTHS)
        d=delta(g)
        rec=dict(case=name,turns=g[0]['turns'],pitch_mm=g[0]['pitch_mm'],mass_fraction=g[0]['mass_fraction'],
                 x10=g[0]['exchange_x'],x30=g[-1]['exchange_x'],actual=d,sign=sgn(d))
        for w,r,t in zip(WIDTHS,g,g[1:]):
            rec['step_from_'+str(w)]=delta([r,t])
        for k in MODELS:
            fit=delta(g,k)
            rec[k]=fit
            rec[k+'_error']=fit-d if d is not None and fit is not None else None
        changes.append(rec)
    write(out/'change_scores.csv',changes)
    steps=[r['step_from_'+str(w)] for r in changes for w in WIDTHS[:-1]]
    q={'total':len(events),'actual_x':stats(r['exchange_x'] for r in events),
       'displacement':stats(r['d'] for r in events),'actual_change':stats(r['actual'] for r in changes),
       'positive':sum(r['sign']==1 for r in changes),
       'all_steps_positive':sum(all(sgn(r['step_from_'+str(w)])==1 for w in WIDTHS[:-1]) for r in changes),
       'step_up':sum(sgn(x)==1 for x in steps),'step_down':sum(sgn(x)==-1 for x in steps),
       'step_small':sum(sgn(x)==0 for x in steps),'steps_missing':sum(x is None for x in steps)}
    for target,data in [('x',events),('change',changes)]:
        records=[r for r in data if all(r[k+'_error'] is not None for k in MODELS)]
        q[target]={}
        for k in MODELS:
            scores=stats(r[k+'_error'] for r in records)
            scores['within_05']=sum(abs(r[k+'_error'])<=.05 for r in records)
            if target=='change':
                scores['correct_direction']=sum(sgn(r[k])==r['sign'] and r['sign']!=0 for r in records)
            q[target][k]=scores
        q[target+'_advantage']=all(q[target]['geometry']['mae']<q[target][k]['mae'] for k in ('uniform','history','chain'))
    q['direction_pass']=q['positive']>=30
    q['all_steps_pass']=q['all_steps_positive']>=30
    q['size_pass']=q['change']['geometry']['within_05']>=30
    q['by_mass']={k:dict(delta=stats(r['actual'] for r in rows),up=sum(r['sign']==1 for r in rows),
                             geometry_error=stats(r['geometry_error'] for r in rows)) for k,rows in by(changes,'mass_fraction').items()}
    return q

def spatial(records):
    groups=[sorted(g,key=lambda r:r['j']) for g in by(records,'case').values()]
    q=dict(geometries=len(groups),possible=len(records),observed=sum(r['x'] is not None for r in records))
    ordered=triple=middle=allseen=allordered=0
    for g in groups:
        v=[r['x'] for r in g if r['x'] is not None]
        mono=all(a>b for a,b in zip(v,v[1:]))
        ordered+=mono
        allseen+=len(g)==len(v)
        allordered+=mono and len(g)==len(v)
        a,b,c=[r['x'] for r in g if abs(r['j'])<=1]
        if None not in (a,b,c):
            triple+=a>b>c
            middle+=abs(b-1)<min(abs(a-1),abs(c-1))
    q.update(in_order=ordered,all_seen=allseen,complete_ordered=allordered,centre_three_ordered=triple,
             centre_closest_of_three=middle)
    q['offsets']={}
    for j,g in sorted(by(records,'j').items()):
        v=[r['x'] for r in g if r['x'] is not None]
        q['offsets'][j]=dict(total=len(g),x=stats(v),abs_gap=stats(abs(a-1) for a in v),
                             before=sum(a>1 for a in v),in_band=sum(.90<=a<=1.10 for a in v))
    return q

def joins(out):
    q={}
    for name in ('primary','smooth'):
        old=read(OLD/(name+'.csv'))
        records=[dict(case=r['case'],j=int(float(r['coil'])-float(r['turns'])/2),
                      x=float(r['B_spring']) if r['B_spring'] else None) for r in old]
        q['T480_'+name]=spatial(records)
    p={(r['case'],r['s'],r['join']):r for r in read(out/'join_forecasts.csv')}
    for s,rows in by(read(out/'joins96.csv'),'s').items():
        records=[dict(case=r['case'],j=int(r['offset']),x=float(r['exchange_x']) if r['exchange_x'] else None) for r in rows]
        z=spatial(records)
        for k in ('geometry','uniform'):
            z[k]=stats(float(p[r['case'],s,r['join']][k])-float(r['exchange_x']) for r in rows if r['exchange_x'])
        q[s]=z
    return q

def gradients(out):
    records=read(out/'levels96.csv')
    checks=[]
    for (case,s),_ in keyed(records).items():
        g=[v for v in records if v['case']==case and v['s']==s]
        assert len(g)==9 and float(g[4]['whole'])==1
        rec=dict(case=case,s=s)
        for key in ('balance','pair_estimate','calibrated_estimate'):
            v=[(float(r[key]) if key=='balance' else -abs(float(r[key])-float(r['whole']))) if r[key] else None for r in g]
            rec[key+'_outer']=int(None not in (v[0],v[4],v[8]) and v[4]>max(v[0],v[8]))
            rec[key+'_strict']=int(complete_increase(v[:5]) and complete_increase(v[4:][::-1]))
        checks.append(rec)
    write(out/'gradient_checks.csv',checks)
    q={}
    for s,rows in list(by(checks,'s').items())+[('all',checks)]:
        q[s]={'n':len(rows),**{k:sum(r[k] for r in rows) for k in checks[0] if k not in ('case','s')}}
    prof=[]
    for s,rows in list(by(records,'s').items())+[('all',records)]:
        for x,g in by(rows,'whole').items():
            d=dict(s=s,x=x,total=len(g),observed=sum(bool(r['time_ms']) for r in g),
                   both_active=sum(r['active']=='1' for r in g))
            for key in ('balance','pair_estimate','calibrated_estimate'):
                numbers=[float(r[key]) if key=='balance' else abs(float(r[key])-float(x)) for r in g if r[key]]
                d[key+'_mean']=mean(numbers) if numbers else None
                d[key+'_median']=median(numbers) if numbers else None
            prof.append(d)
    write(out/'profiles.csv',prof)
    return q

def score(out):
    q=dict(predictions=estimates(out),space=joins(out),gradient=gradients(out),
           refinement=compare_mesh(out,48,96))
    with (out/'results.json').open('x',encoding='utf8') as f:
        json.dump(q,f,indent=2,allow_nan=False)
        f.write('\n')
    print('Central exchanges',q['predictions']['actual_x']['n'])
    print('Refinement',q['refinement'][:15])
    print('Gradient',q['gradient']['all'])
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    score(p.parse_args().out)
