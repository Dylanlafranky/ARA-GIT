"""T485. Grade the frozen issue file against recorded angles, with shape kept retrospective."""
from predict_halves import *


def columns(rows,key):
    return np.array([float(r[key]) for r in rows])


def shapes(t,y,p,l,c,r):
    s = np.arange(1,100)/100
    def outward(i,j):
        return np.interp(t[i]+s*(t[j]-t[i]),t,y)-y[i]
    left,right,last = outward(c,l),outward(c,r),outward(p,l)
    height = y[r]-y[c]
    actual = right/height
    spec = dict(mirror=left/(y[l]-y[c]),ramp=s,circle=.5*(1-np.cos(np.pi*s)),
                previous=last/(y[l]-y[p]))
    out = {m+'_shape':abs(z-actual).mean() for m,z in spec.items()}
    out['native_deg'] = np.degrees(abs(left-right).mean())
    out['native_fraction'] = abs(left-right).mean()/height
    return out, actual, spec


def full_wave(t,y,ex,row):
    seq,k,p,l,c = (int(row[f]) for f in ('seq','issue','prior','left','turn'))
    assert ex[seq][1]==k and ex[seq][0]==c
    if seq+1>=len(ex):
        return None
    r = ex[seq+1][0]
    assert p<l<c<=k<=r and y[r]>y[c]
    a,b = t[c]-t[l],t[r]-t[c]
    clock = 2*a/(a+b)
    d = dict(run=row['run'],arm=int(row['arm']),seq=seq,issue=k,prior=p,left=l,turn=c,right=r,
             left_s=t[l],trough_s=t[c],right_s=t[r],issue_s=t[k],
             drop_ms=1000*a,rise_ms=1000*b,lead_ms=1000*(t[r]-t[k]),clock=clock,
             rise_minus_drop_ms=1000*(b-a),drop_deg=np.degrees(y[l]-y[c]),rise_deg=np.degrees(y[r]-y[c]),
             at_issue=int(r==k),cross_s='',cross_to_low_ms='',physical_clock='')
    for key in BASE:
        guess = float(row[key+'_s'])
        d[key+'_ms'] = 1000*abs(guess-t[r])
        d[key+'_deg'] = np.degrees(abs(float(row[key+'_angle'])-y[r]))
        d[key+'_expired'] = int(guess<=t[k]+1e-12)
    if y[l]>0 and y[c]<0:
        j = l+int(np.flatnonzero(y[l:c+1]<=0)[0])
        z = t[j-1]+y[j-1]/(y[j-1]-y[j])*(t[j]-t[j-1])
        d.update(cross_s=z,cross_to_low_ms=1000*(t[c]-z),physical_clock=2*(z-t[l])/a)
    d.update(shapes(t,y,p,l,c,r)[0])
    return d


def observations(out):
    forecasts = prev.read(out/'forecasts.csv')
    paths, peaks, counts = [],[],[]
    with np.load(out/'positions.npz') as geo:
        for run in RUNS:
            t,a = prev.angles(run)
            for arm in ARMS:
                y = a[:,arm-1]
                ex = prev.turns(y)
                rows = [r for r in forecasts if r['run']==run and int(r['arm'])==arm]
                def arr(name):
                    return geo[f'{run}_{arm}_{name}']
                k = arr('issue')
                assert np.array_equal(k, columns(rows,'issue'))
                valid = k+80<len(t)
                actual = point_at(t,a,k[valid]+80)
                errs = {name: np.degrees(angle(arr(name)[valid],actual))[...,0]
                        for name in ['stay','arc20','arc80','mirror']}
                observed_q = a[k[valid]+80]
                same = np.degrees(abs(observed_q-arr('angle_now')[valid]))
                refl = np.degrees(abs(observed_q-arr('angle_mirror')[valid]))
                n = dict(run=run,arm=arm,issued=len(k),local_tail=int((~valid).sum()),
                         low=int(columns(rows,'low').sum()),eligible=int(columns(rows,'eligible').sum()),
                         incomplete=0,local_mirror=0,inside=0,at_issue=0)
                for row in rows:
                    if not int(row['eligible']):
                        continue
                    cycle = full_wave(t,y,ex,row)
                    if cycle is None:
                        n['incomplete']+=1
                    else:
                        n['at_issue']+=cycle['at_issue']
                        peaks.append(cycle)
                for i,j in enumerate(np.flatnonzero(valid)):
                    row = rows[j]
                    mirror = int(row['mirror_available'])
                    inside = int(row['inside_left'])
                    n['local_mirror']+=mirror
                    n['inside']+=inside
                    g = dict(run=run,arm=arm,seq=int(row['seq']),issue=int(k[j]),low=int(row['low']),
                             mirror_ok=mirror,inside=inside,horizon_ms=1000*(t[k[j]+80]-t[k[j]]))
                    for link_idx,link in enumerate(LINKS):
                        for m,value in errs.items():
                            g[m+'_'+link]=value[i,link_idx] if m!='mirror' or mirror else ''
                        g['gain_'+link]=g['stay_'+link]-g['arc20_'+link]
                    g['D']=g['gain_23']-g['gain_12']
                    for j2 in range(3):
                        g['hold_deg_'+str(j2+1)]=same[i,j2]
                        g['mirror_deg_'+str(j2+1)]=refl[i,j2] if mirror else ''
                    paths.append(g)
                counts.append(n)
    return paths,peaks,counts


def group(rows,run,arm):
    allowed = FREE if run=='free' else (run,)
    return [r for r in rows if r['run'] in allowed and (arm=='all' or r['arm']==arm)]


def mean(rows,key):
    return float(columns(rows,key).mean())


def phase_summary(rows,run,arm):
    a = group(rows,run,arm)
    clock = columns(a,'clock')
    z = [r for r in a if r['cross_s']!='']
    out = dict(run=run,arm=arm,n=len(a),median_clock=np.median(clock),
               median_offset=np.median(abs(clock-1)),within=int((abs(clock-1)<=.1+1e-10).sum()),
               n_cross=len(z),cross_to_low_med_ms=np.median(columns(z,'cross_to_low_ms')) if z else '',
               physical_clock_med=np.median(columns(z,'physical_clock')) if z else '')
    for m in BASE:
        for unit in ('ms','deg'):
            key = m+'_'+unit
            out[key]=mean(a,key)
        out[m+'_expired']=int(columns(a,m+'_expired').sum())
    for m in SHAPES:
        out[m+'_shape']=mean(a,m+'_shape')
    for key in ('native_deg','native_fraction','rise_ms','drop_ms'):
        out[key]=mean(a,key)
    return out


def local_summary(rows,run,arm,scope):
    a = group(rows,run,arm)
    if scope!='all':
        a = [r for r in a if r[scope]]
    report = dict(run=run,arm=arm,scope=scope,n=len(a))
    for name in ('stay','arc20','arc80','gain','mirror'):
        for link in LINKS:
            k = name+'_'+link
            report[k]='' if name=='mirror' and scope=='all' else mean(a,k)
    report['D']=mean(a,'D')
    for tag in ('hold','mirror'):
        for j in ARMS:
            key = tag+'_deg_'+str(j)
            report[key] = mean(a,key) if scope!='all' else ''
        report[tag+'_source']=float(np.mean([r[tag+'_deg_'+str(arm)] for r in a])) if scope!='all' else ''
        report[tag+'_other']=float(np.mean([r[tag+'_deg_'+str(j)] for r in a for j in ARMS
                                            if j!=arm])) if scope!='all' else ''
    return report


def blocks(x,rng):
    n=len(x)
    start=rng.integers(0,n,(5000,(n+7)//8,1))
    ids=((start+np.arange(8))%n).reshape(5000,-1)[:,:n]
    return x[ids].sum(axis=1)


def intervals(paths,peaks):
    out = {}
    rng = np.random.default_rng(485)
    def record(name,sums,n):
        out[name]=np.quantile(sums/n,[.025,.975]).tolist()
    for arm in ARMS:
        sums = sum(blocks(columns(group(paths,r,arm),'D'),rng) for r in FREE)
        record(f'D_arm{arm}',sums,len(group(paths,'free',arm)))
    rng = np.random.default_rng(1485)
    for ref in ('previous','typical'):
        sums=0
        for run in FREE:
            for arm in ARMS:
                a=group(peaks,run,arm)
                sums+=blocks(columns(a,ref+'_ms')-columns(a,'mirror_ms'),rng)
        record('timing_gain_over_'+ref,sums,len(group(peaks,'free','all')))
    return out

def score(out):
    assert manifest(out)==json.loads((out/'freeze.json').read_text())
    paths,peaks,counts=observations(out)
    loc=[local_summary(paths,r,a,s) for r in (*RUNS,'free') for a in ARMS
         for s in ('all','mirror_ok','inside')]
    wave=[phase_summary(peaks,r,a) for r in (*RUNS,'free') for a in (*ARMS,'all')]
    # Exact control. Every arm-1 20 -> 80 comparison has already been reported.
    old=prev.read(OLD/'results/horizons.csv')
    for r in (*prev.TEST,'free'):
        u=next(z for z in loc if z['run']==r and z['arm']==1 and z['scope']=='all')
        for link in LINKS:
            prior=next(z for z in old if z['run']==r and z['link']==link and z['past_ms']=='20'
                       and z['ahead_ms']=='80')
            assert u['n']==int(prior['n'])
            for key in ('stay','arc20'):
                assert abs(u[key+'_'+link]-float(prior['stay' if key=='stay' else 'arc']))<1e-9
    edge=[r for r in loc if r['run'] in FREE and r['scope']=='all' and r['arm']!=2]
    pooled=[r for r in wave if r['run'] in FREE and r['arm']=='all']
    criteria = dict(trigger_switch=all((2-r['arm'])*r['D']>0 for r in edge),
                    strong_switch=all((2-r['arm'])*r['gain_12']<0<(2-r['arm'])*r['gain_23'] for r in edge),
                    timing=all(r['mirror_ms']<min(r['previous_ms'],r['typical_ms']) for r in pooled),
                    shape_ramp=all(r['mirror_shape']<r['ramp_shape'] for r in pooled),
                    shape_specific=all(r['mirror_shape']<min(r['circle_shape'],r['previous_shape']) for r in pooled))
    for name,table in [('counts',counts),('local',paths),('cycles',peaks),('local_summary',loc),('phase_summary',wave)]:
        prev.save(out/(name+'.csv'),table)
    prev.dump(out/'verdict.json',dict(criteria=criteria,descriptive_intervals=intervals(paths,peaks)))
    print('criteria',criteria)
    for r in loc:
        if r['scope']=='all':
            print(r['run'],r['arm'],r['n'],'G12 G23 D',
                  *[round(r[k],2) for k in ('gain_12','gain_23','D')])
    for r in wave:
        if r['arm']=='all' or r['run']=='free':
            print(r['run'],r['arm'],r['n'],'ms',*[round(r[k+'_ms'],1) for k in BASE],
                  'shape %',*[round(100*r[k+'_shape'],2) for k in SHAPES])


if __name__=='__main__':
    score(Path(sys.argv[1]))
