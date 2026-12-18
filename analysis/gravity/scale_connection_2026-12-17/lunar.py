"""Test the choices in before.md using only the saved states (Python 3.10+)."""
import csv
import json
import math
import hashlib
from datetime import datetime, timedelta
from statistics import mean
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'results'
with (ROOT.parent/'GR_NEWTON_ARA_COMPACTNESS_EXAMPLES.csv').open(encoding='utf-8-sig') as stream:
    SUN = next(row for row in csv.DictReader(stream) if row['name']=='Sun (IAU nominal)')
MU = float(SUN['mu_m3_s2']) / 1e9  # km^3/s^2
assert math.isclose(MU,132712440000.,rel_tol=1e-14)
EPOCH = datetime(2025,1,1)

def save_csv(filename, rows):
    OUT.mkdir(exist_ok=True)
    with (OUT/filename).open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def read_states(name,folder='',year=2025):
    filename = ROOT/'data'/folder/(name+'.csv')
    meta = json.loads((filename.parent/'horizons.json').read_text(encoding='utf-8'))[name]
    start = datetime(year,1,1)
    count = (datetime(year+1,1,1)-start).days*4
    jd0 = 2460676.5 + (start-EPOCH).days
    assert hashlib.sha256(filename.read_bytes()).hexdigest()==meta['sha256']
    rows=[]
    with filename.open(encoding='ascii') as f:
        source=csv.reader(f)
        next(source)
        for i,line in enumerate(source):
            jd,*state=map(float,line)
            assert len(state)==6 and jd==jd0 + i/4 and all(map(math.isfinite,state))
            rows.append((state[:3],state[3:]))
    assert len(rows)==count+1==meta['epochs']
    return rows

def dot(a,b):
    return math.fsum(i*j for i,j in zip(a,b))

def cross(a,b):
    x,y,z=a
    p,q,r=b
    return (y*r-z*q,z*p-x*r,x*q-y*p)

def diff(a,b):
    return tuple(i-j for i,j in zip(a,b))

def advance(q,v,t):
    return tuple(i+t*j for i,j in zip(q,v))

def times(a,f):
    return tuple(i*f for i in a)

def norm(a):
    return math.hypot(*a)

def sign(x):
    return int(x>0)-int(x<0)

def child(q,v):
    r=norm(q)
    hvec=cross(q,v)
    h=norm(hvec)
    assert r>0 and h>0
    return h,h/r**2,times(hvec,1/h),dot(q,v)/r

def solar(q,s,n):
    r,R,D=norm(q),norm(s),norm(diff(s,q))
    x=2*R/(R+D)
    y=1+dot(n,cross(q,s))/(r*R)
    z=sign(x-1)*sign(y-1)
    # A direct vector calculation and a scalar reconstruction from two cuts.
    delta_a=diff(times(diff(s,q),MU/D**3),times(s,MU/R**3))
    rate=dot(n,cross(q,delta_a))
    cuts=MU*r/(R*R)*(y-1)*((x/(2-x))**3-1)
    assert math.isclose(cuts,rate,rel_tol=3e-11,abs_tol=3e-14)
    assert z==sign(rate)
    return x,y,z,rate

def predict(moon,sun,seconds):
    """No later state enters this function."""
    q,v=moon
    s,u=sun
    h,w,n,vr=child(q,v)
    x,y,z,rate=solar(q,s,n)
    qa,sa=advance(q,v,seconds/2),advance(s,u,seconds/2)
    xmid,ymid,zmid,mrate=solar(qa,sa,n)
    r=norm(q)
    transfer=rate/r**2
    scale=-2*w*vr/r
    return dict(r_km=r, radial_kms=vr, start_h_km2s=h, start_w_rad_s=w,
                x=x,y=y,x_half_linear=xmid,y_half_linear=ymid,
                h_one_x=sign(x-1), h_one_y=sign(y-1),h_two=z,h_half=zmid,
                pred_dh_start=rate*seconds,pred_dh_half=mrate*seconds,
                w_scale=sign(scale),w_full=sign(transfer+scale),
                dw_scale=scale*seconds, dw_transfer=transfer*seconds)

def cadences(moons,suns,step,epoch=EPOCH):
    rows=[]
    for i in range(0,len(moons)-step,step):
        row={'start_tdb':(epoch+timedelta(hours=i*6)).isoformat(timespec='minutes'),
             'hours':6*step, **predict(moons[i],suns[i],step*21600)}
        # Use future values only for scoring and diagnosing the predictions.
        j=i+step
        h,w,n,_=child(*moons[j])
        end_x,end_y,_,_=solar(moons[j][0],suns[j][0],n)
        dh=h-row['start_h_km2s']
        dw=w-row['start_w_rad_s']
        row.update(prev_dh=rows[-1]['actual_dh'] if rows else '',
                   actual_dh=dh,actual_dw=dw,h_sign=sign(dh),w_sign=sign(dw),
                   h_wrong=int(sign(dh)!=row['h_two']),
                   half_wrong=int(sign(dh)!=row['h_half']),
                   w_wrong=int(sign(dw)!=row['w_full']),
                   x_switch=int(sign(end_x-1)!=row['h_one_x']),
                   y_switch=int(sign(end_y-1)!=row['h_one_y']))
        rows.append(row)
    return rows

def errors(rows, label, model):
    pred=[model(t) for t in rows]
    true=[t['actual_dh'] for t in rows]
    delta=[a-b for a,b in zip(pred,true)]
    return dict(hours=rows[0]['hours'], method=label, total=len(rows),
                correct=sum(sign(a)==sign(b) for a,b in zip(pred,true)),
                ties=sum(z==0 for z in pred), mae=mean(map(abs,delta)),
                rmse=math.sqrt(mean(d*d for d in delta)), max_abs=max(map(abs,delta)))

def summary(rows):
    def hits(label,ref='h_sign',group=rows):
        return sum(r[label]==r[ref] for r in group)
    def count(fn):
        return sum(bool(fn(r)) for r in rows)
    missed=[r for r in rows if r['h_wrong']]
    a,b=hits('w_scale','w_sign'),hits('w_full','w_sign')
    return dict(hours=rows[0]['hours'],n=len(rows),h_up=count(lambda r:r['h_sign']==1),
                h_ties=count(lambda r:r['h_sign']==0),x=hits('h_one_x'),y=hits('h_one_y'),
                both=hits('h_two'),both_half=hits('h_half'),h_persistence=sum(
                    sign(r['prev_dh'])==r['h_sign'] for r in rows[1:]),
                matched_both=hits('h_two',group=rows[1:]),
                n_persistence=len(rows)-1, h_wrong=len(missed),
                miss_x_switch=sum(r['x_switch'] for r in missed),
                miss_y_switch=sum(r['y_switch'] for r in missed),
                miss_neither=sum(not (r['x_switch'] or r['y_switch']) for r in missed),
                x_switches=count(lambda r:r['x_switch']),y_switches=count(lambda r:r['y_switch']),
                w_scale=a,w_full=b,w_ties=count(lambda r:r['w_sign']==0),
                fixed_by_full=count(lambda r:r['w_scale']!=r['w_sign']==r['w_full']),
                broken_by_full=count(lambda r:r['w_scale']==r['w_sign']!=r['w_full']),
                h_w_opposite=count(lambda r:r['w_sign']*r['h_sign']<0),
                h_up_w_down=count(lambda r:r['h_sign']==1 and r['w_sign']==-1))

def main():
    moons=read_states('moon')
    suns=read_states('sun')
    sums=[]
    err=[]
    for step in (1,4,12):
        rows=cadences(moons,suns,step)
        save_csv(f'lunar_{6*step}h.csv',rows)
        sums.append(summary(rows))
        print(sums[-1])
        for name,field in [('no_change',None),('start','pred_dh_start'),
                            ('linear_half','pred_dh_half'),('persistence','prev_dh')]:
            err.append(errors(rows[1:] if field=='prev_dh' else rows,name,
                              lambda r:r[field] if field else 0.))
        print('MAE, km^2/s:',[(e['method'], round(e['mae'],6)) for e in err[-4:]])
        if step==1:
            save_csv('lunar_exceptions.csv',[r for r in rows if r['h_wrong'] or r['half_wrong'] or r['w_wrong']])
    save_csv('lunar_scores.csv',sums)
    save_csv('lunar_errors.csv',err)

if __name__=='__main__':
    main()
