"""T479 results. Every table is derived from the saved inputs and event rows."""
from pathlib import Path
import csv,json,statistics as st,math
from argparse import ArgumentParser
from predict import verify,PHI_X
from predict_power import read_power
def read(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))
def write(rows,path):
    with path.open('x',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def stats(x):
    return dict(n=len(x),min=min(x),max=max(x),mean=st.mean(x),median=st.median(x)) if x else {'n':0}
def score(values,nom=.75):
    a=[float(x) for x in values if x!='']
    e=[abs(x-nom) for x in a]
    return dict(total=len(values),observed=len(a),broad=sum(y<=.1 for y in e),
                narrow=sum(y<=.005 for y in e),mae=st.mean(e) if e else None,values=stats(a))
def ridge(rows,event='empty'):
    rows=[r for r in rows if r[event+'_spring']]
    hit=[r for r in rows if abs(float(r[event+'_coil'])-1)<=.10]
    return dict(coil=len(hit),joint=sum(abs(float(r[event+'_spring'])-.75)<=.1 for r in hit))
def diff(a,b,key):
    errs=[abs(float(r[key])-float(t[key])) for r,t in zip(a,b,strict=True) if r[key] and t[key]]
    mism=sum(bool(r[key])!=bool(t[key]) for r,t in zip(a,b,strict=True))
    return dict(worst=max(errs,default=None),presence_mismatch=mism,over005=sum(x>.005 for x in errs))
def main(out):
    P={p['case']:p for p in verify(out)}
    cases=read(out/'mesh96/cases.csv')
    halves=read(out/'mesh96/halves.csv')
    assert len(cases)==84 and len(halves)==1752
    report={}
    def selection(rows,w=.1,off=0,allparts=False):
        return [r for r in rows if float(r['width'])==w and float(r['offset_turn'])==off and
                (allparts or r['selected']=='True')]
    rows=selection(halves)
    assert [r['case'] for r in rows]==list(P) and all(P[r['case']]['half']==r['half'] for r in rows)
    c={r['case']:r for r in cases if float(r['width'])==.1}
    additional=[]
    for r in rows:
        info=P[r['case']]
        rec={k:info[k] for k in ('case','turns','pitch_mm','mass_ratio','half','coil')}
        for key in ['empty_ms','empty_spring','empty_coil','pitch_spring','swap_spring','low_spring','high_spring']:
            rec[key]=r[key]
        for key in ('halfway_spring','probe_ms','probe_coil','probe_half','probe_other','trough_x','trough_ms'):
            rec[key]=c[r['case']][key]
        for key in ('quarter','phi','front','midpoint','synchronous'):
            rec['abs_error_'+key]=abs(float(r['empty_spring'])-float(info[key])) if r['empty_spring'] else None
        additional.append(rec)
    write(additional,out/'primary.csv')
    report['primary']={key:stats([r['abs_error_'+key] for r in additional if r['empty_spring']])
                        for key in ('quarter','phi','front','midpoint','synchronous')}
    report['phi']=score([r['empty_spring'] for r in rows],PHI_X)
    report['primary'].update(ridge(rows))
    report['halfway']=score([r['halfway_spring'] for r in c.values()])
    report['at_quarter']={'coil_at_ridge':sum(abs(float(r['probe_coil'])-1)<=.10 for r in c.values()),
                          'half_at_1pct':sum(float(r['probe_half'])<=.02 for r in c.values()),
                          'half_x':stats([float(r['probe_half']) for r in c.values()])}
    report['exceeded_initial']={key:sum(float(r[key])>2.00001 for r in rows) for key in ['half_max_x','coil_max_x']}
    for s in (.1,.3):
        for off in (0,.25):
            focus=selection(halves,s,off)
            allh=selection(halves,s,off,True)
            o={k:score([r[k+'_spring'] for r in focus]) for k in ('low','empty','high','pitch','swap')}
            o['ridge']=ridge(focus)
            o['all']=score([r['empty_spring'] for r in allh])
            o['all'].update(ridge(allh))
            o['all']['cases_with_broad']=len({r['case'] for r in allh if r['empty_spring'] and abs(float(r['empty_spring'])-.75)<=.10})
            report[f's{s}_offset{off}']=o
    report['by_end_mass']={m:score([r['empty_spring'] for r in rows if P[r['case']]['mass_ratio']==m])
                           for m in ['0','0.15','1']}
    report['mesh']={}
    for coarse,fine in ((24,48),(48,96),(96,192)):
        left=read(out/f'mesh{coarse}/halves.csv')
        right=read(out/f'mesh{fine}/halves.csv')
        keep={r['case'] for r in right}
        left=[r for r in left if r['case'] in keep]
        assert all((r['case'],r['offset_turn'],r['half'],r['width'])==(q['case'],q['offset_turn'],q['half'],q['width']) for r,q in zip(left,right,strict=True))
        report['mesh'][f'{coarse}_{fine}']={k:diff(selection(left),selection(right),k) for k in
            ('empty_spring','empty_coil','pitch_spring','swap_spring')}
    ctrl=[r for m in (24,48,96,192) for r in read(out/f'mesh{m}/cases.csv')]
    report['worst']={k:max(float(r[k]) for r in ctrl if r[k]) for k in ('energy_error','mirror_error','sync_error')}
    power=read(out/'power96.csv')
    assert len(power)==18 and [r['case'] for r in power]==[r['case'] for r in read_power(out)]
    b=report['power']={}
    for e in ('peak','empty'):
        b[e]=score([r[e+'_spring'] for r in power])
        b[e].update(ridge(power,e))
        b[e]['phi']=score([r[e+'_spring'] for r in power],PHI_X)
        b[e]['resolution']=diff(read(out/'power48.csv'),power,e+'_spring')
    for k in ('first','second'):
        b[k+'_at_1pct']=sum(float(r['peak_'+k])<=.02 for r in power)
    b['interior_positive']=sum(r['at_limit']=='False' and float(r['peak_W'])>0 for r in power)
    b['balance_error']=max(float(r['balance_error']) for r in power)
    b['coil_x']=stats([float(r['peak_coil']) for r in power])
    b['mass_order']=sum(float(a['peak_spring'])>float(v['peak_spring'])>float(d['peak_spring']) for a,v,d in zip(power[::3],power[1::3],power[2::3]))
    width=read(out/'widths96.csv')
    assert len(width)==60
    q=report['widths']={}
    q['resolution']={k:diff(read(out/'widths48.csv'),width,k) for k in ('ratio','peak_spring','empty_spring')}
    q['balance_error']=max(float(r['balance_error']) for r in width)
    q['light_mae']={}
    for size in sorted(set(float(r['piece_turns']) for r in width)):
        light=[float(r['ratio']) for r in width if float(r['mass_ratio'])==.05 and float(r['piece_turns'])==size]
        q['light_mae'][str(size)]=st.mean(abs(x-.5) for x in light)
    h=[r for r in width if float(r['piece_turns'])==.5]
    write(h,out/'pairs.csv')
    light=[float(r['ratio']) for r in h[::2]]
    heavy=[float(r['ratio']) for r in h[1::2]]
    q.update(light=stats(light),heavy=stats(heavy),light_hits=sum(.45<=x<=.55 for x in light),
             heavy_hits=sum(x>.70 for x in heavy),increased=sum(b>a for a,b in zip(light,heavy)),
             peak=score([r['peak_spring'] for r in h]),empty=score([r['empty_spring'] for r in h]))
    event=report['s0.1_offset0']['empty']
    report['decision']={'raw':event['broad']>=32,'nested':report['primary']['joint']>=32,
        'better_than_comparisons':all(report['primary']['quarter']['mean']<report['primary'][x]['mean'] for x in ('synchronous','front','midpoint')),
        'peak':b['peak']['broad']>=14,'pairs':q['light_hits']>=5 and q['heavy_hits']>=5 and q['increased']==6,
        'half_best':q['light_mae']['0.5']<min(x for k,x in q['light_mae'].items() if k!='0.5')}
    with (out/'summary.json').open('x',encoding='utf8') as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write('\n')
    print(report['decision'])
if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('output',type=Path)
    main(parser.parse_args().output)
