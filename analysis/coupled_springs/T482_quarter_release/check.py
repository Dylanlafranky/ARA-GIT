"""Grade the two predeclared contrasts. Reconstruct primary events from saved samples."""
from prepare import *
def grade(out):
    forecast={r['case']:r for r in locked(out)}
    releases=[]
    for m in (48,96,192):
        rows=read(out/f'releases_{m}.csv')
        hits=read(out/f'events_{m}.csv')
        assert len(rows)==10
        for row in rows:
            e=[v for v in hits if v['case']==row['case'] and v['window_ms']==row['window_ms']]
            assert len(e)==int(row['crossings'])>0
            win=max(e,key=lambda v:float(v['power_uW']))
            assert win['x']==row['x'] and win['chosen']=='1'
            assert abs(float(row['moving_share'])-.5)<=.002 and float(row['retained'])>=.995
            assert float(row['energy_error'])<1e-5
        releases.extend(rows)
    grid={(int(r['mesh']),r['case'],float(r['window_ms'])):r for r in releases}
    comparisons=[]
    for pair in PAIRS:
        for mesh in (48,96,192):
            for width in (0,.1):
                names=[pair+'_'+k for k in ('outer','inner')]
                o,i=[grid[mesh,n,width] for n in names]
                delta=float(i['x'])-float(o['x'])
                result=dict(pair=pair,mesh=mesh,window_ms=width,observed_delta=delta,
                     delta_ms=float(i['time_ms'])-float(o['time_ms']),outer_uW=o['power_uW'],inner_uW=i['power_uW'])
                for model in ('half','quarter','chain32','chain64'):
                    a,b=[float(forecast[n][model]) for n in names]
                    result[model+'_shift']=b-a
                    result[model+'_shift_error']=abs(b-a-delta)
                    result[model+'_outer_error']=abs(a-float(o['x']))
                    result[model+'_inner_error']=abs(b-float(i['x']))
                result['resolved']=int(abs(delta)>=.01)
                result['quarter_pass']=int(delta>=.01 and result['quarter_shift_error']<=.05)
                comparisons.append(result)
    x_gap=max(abs(float(grid[96,n,w]['x'])-float(grid[192,n,w]['x'])) for n in forecast for w in (0,.1))
    d_gap=max(abs(r['observed_delta']-s['observed_delta']) for r in comparisons for s in comparisons
             if r['mesh']==96 and s['mesh']==192 and r['window_ms']==s['window_ms'] and s['pair']==r['pair'])
    assert x_gap<.005 and d_gap<.005
    sample=read(out/'paths.csv')
    errors={}
    for key in forecast:
        g=[r for r in sample if r['case']==key]
        get=lambda k:np.array([float(r[k]) for r in g])
        t,x,l,r=map(get,['time_ms','x','loss4_uW','loss5_uW'])
        diff=l-r
        j=np.flatnonzero((diff[:-1]>0)&(diff[1:]<=0))
        f=diff[j]/(diff[j]-diff[j+1])
        interp=lambda z:z[j]+f*(z[j+1]-z[j])
        best=np.argmax(interp(l))
        errors[key]=abs(interp(x)[best]-float(grid[96,key,0]['x']))
        assert errors[key]<.005
        # Loss in microwatts integrated in seconds yields microjoules.
        for u,rate in [('u4_uJ',l),('u5_uJ',r)]:
            assert abs(get(u)[0]-get(u)[-1]-np.trapezoid(rate,t/1000))<.001
    summary=dict(max_x_change=x_gap,max_delta_change=d_gap,from_samples=errors,
        least_retained=min(float(v['retained']) for v in releases),
        worst_half_gap=max(abs(float(v['moving_share'])-.5) for v in releases),
        worst_quarter_gap=max(float(v['max_quarter_gap']) for v in releases),
        worst_energy_error=max(float(v['energy_error']) for v in releases),
        primary=[r for r in comparisons if r['mesh']==96 and r['window_ms']==0])
    if (out/'audit.json').exists():
        assert json.loads((out/'audit.json').read_text())==summary
        assert read(out/'paired.csv')==[{k:str(v) for k,v in row.items()} for row in comparisons]
    else:
        save(out/'paired.csv',comparisons)
        (out/'audit.json').write_text(json.dumps(summary,indent=2)+'\n')
    print({k:v for k,v in summary.items() if k!='primary'})
    for r in summary['primary']:
        print(r['pair'],r['observed_delta'],r['delta_ms'],r['outer_uW'],r['inner_uW'])
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('out',type=Path)
    grade(p.parse_args().out)
