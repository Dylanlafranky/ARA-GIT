"""Earth, Moon and Sun. Python 3.10+ standard library. All fits use geocentric angular histories."""
import csv
import hashlib
import io
import json
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent/'scale_connection_2026-12-17'/'data'
OUT = HERE/'results'
DAY = 86400.0
DT = DAY/4
MOON_RADIUS = 1737.4
SUN_RADIUS = 695700.0
# GM in km^3/s^2. Kept outside the inverse. DE440 kernel, bodies 301, 10 and 399.
MOON_GM = 4902.80011845755
SUN_GM = 132712440041.27942
EARTH_GM = 398600.43550702266


def save(name, rows):
    with (OUT/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def dot(a,b):
    return sum(u*v for u,v in zip(a,b))


def scale(a,k):
    return tuple(x*k for x in a)


def add(a,b,k=1):
    return tuple(u+k*v for u,v in zip(a,b))


def norm(a):
    return math.hypot(*a)


def unit(a):
    return scale(a,1/norm(a))


def share(a,b):
    return 2*a/(a+b)


def read(year,body):
    root=DATA if year==2025 else DATA/'earth2016'
    meta=json.loads((root/'horizons.json').read_text(encoding='utf8'))[body]
    payload=(root/(body+'.csv')).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(payload).hexdigest()==meta['sha256']
    head=' '.join(meta['headers'])
    assert 'Earth (399)' in head and 'KM-S' in head and 'ICRF' in head
    table=csv.reader(io.StringIO(payload.decode('ascii')))
    assert next(table)[1:4]==['x_km','y_km','z_km']
    jd0=2451544.5+(datetime(year,1,1)-datetime(2000,1,1)).days
    vectors=[]
    for i,row in enumerate(table):
        assert float(row[0])==jd0+i/4
        vectors.append(tuple(map(float,row[1:4])))
    assert len(vectors)==meta['epochs']==(1461 if year==2025 else 1465)
    return vectors


def sky(year):
    # Observation simulator. No distances or velocities passed to the estimator.
    pairs=zip(read(year,'moon'),read(year,'sun'))
    return [(unit(m),math.asin(MOON_RADIUS/norm(m)),unit(s),math.asin(SUN_RADIUS/norm(s)))
            for m,s in pairs]


def second(seq,i,width):
    c={3:(1,-2,1),5:(-1/12,4/3,-5/2,4/3,-1/12),
       7:(1/90,-3/20,3/2,-49/18,3/2,-3/20,1/90)}[width]
    return tuple(math.fsum(w*seq[i+j-width//2][k] for j,w in enumerate(c))/DT**2 for k in range(3))


def measures(obs,width=7):
    # X is in Moon radii and Y in Sun radii. Units on the two axes differ.
    x=[scale(m,1/math.sin(a)) for m,a,s,b in obs]
    y=[scale(s,1/math.sin(b)) for m,a,s,b in obs]
    return prepare_vectors(x,y,width,obs)


def prepare_vectors(x,y,width=7,obs=None):
    """Each vector series can use a separate constant unit of length."""
    rows=[]
    for i in range(width//2,len(x)-width//2):
        u,v=(unit(x[i]),unit(y[i])) if obs is None else (obs[i][0],obs[i][2])
        X,Y=norm(x[i]),norm(y[i])
        t=dot(u,v)
        w=add(v,u,-t) # solar direction transverse to Moon
        z=add(u,v,-t) # lunar direction transverse to Sun
        a=second(x,i,width)
        b=second(y,i,width)
        ap=add(a,u,-dot(a,u))
        bp=add(b,v,-dot(b,v))
        rows.append(dict(i=i,X=X,Y=Y,t=t,w2=dot(w,w),z2=dot(z,z),a_w=dot(ap,w),b_z=dot(bp,z),
                         ar=dot(a,u),at2=dot(ap,ap),bt2=dot(bp,bp)))
    return rows


def solar_basis(X,Y,t,lam):
    # lam = Rmoon/Rsun. H-1 calculated without subtracting near-equal terms.
    if lam==0:
        return 3*t*X/(Y**3)
    q=lam*X/Y
    return math.expm1(-1.5*math.log1p(q*q-2*q*t))/(lam*Y*Y)


def fit_sun(rows):
    # At each possible ratio, profile out the linear solar parameter B.
    usable=[(r['X'],r['Y'],r['t'],r['w2'],r['a_w']) for r in rows]
    limit=min(r['Y']/r['X'] for r in rows)*(1-1e-10)
    def solve(lam,refine=False):
        num=den=0.0
        projected=[]
        for X,Y,t,w2,aw in usable:
            f=solar_basis(X,Y,t,lam)
            num+=f*aw
            den+=w2*f*f
            if refine and w2>0:
                projected.append((w2,aw/w2,f))
        B=num/den
        if refine:
            # Same least squares, avoiding loss of precision when two nearly equal
            # explained sums of squares are compared. Constant orthogonal residual omitted.
            return math.fsum(w2*(a-B*f)**2 for w2,a,f in projected),B
        return -num*B,B
    # Search equally across the whole allowed interval, then refine the best bracket.
    count=256
    mesh=[limit*i/count for i in range(count+1)]
    best=min(range(len(mesh)),key=lambda i:solve(mesh[i])[0])
    left=mesh[max(0,best-1)]
    right=mesh[min(count,best+1)]
    for _ in range(53):
        a,b=left+(right-left)/3,right-(right-left)/3
        if solve(a,True)[0]<solve(b,True)[0]:
            right=b
        else:
            left=a
    lam=min([0.0,(left+right)/2,limit],key=lambda t:solve(t,True)[0])
    return lam,solve(lam)[1],solve(0)[1]


def fit(rows):
    lam,B,linear=fit_sun(rows)
    out=dict(lam=lam,B_s2=B,linear_B_s2=linear)
    if lam==0:
        return out
    num=den=na=da=0.0
    for r in rows:
        X,Y,t=r['X'],r['Y'],r['t']
        q=lam*X/Y
        H=(1+q*q-2*q*t)**-1.5
        h=-lam*(1-q**3*H)/X**2
        num+=h*r['b_z']
        den+=h*h*r['z2']
        rad=B*((t-q)*H-t)/(lam*Y**2)
        f=-1/X**2
        na+=f*(r['ar']-rad)
        da+=f*f
    L=num/den  # GM_moon / R_moon^3
    A=na/da    # (GM_earth + GM_moon) / R_moon^3
    return dict(**out,Q=1/lam,L_s2=L,A_s2=A,E_s2=A-L,matched_C_ratio=L/B,
                sun_moon_pull_ratio=B/(L*lam),earth_moon_mass_ratio=(A-L)/L)


def score(rows,model):
    lam=model['lam']
    out={}
    for mode,frac,B in [('tide',0,model['linear_B_s2']),('full',lam,model['B_s2'])]:
        residual=0.0
        for r in rows:
            y=B*solar_basis(r['X'],r['Y'],r['t'],frac)
            residual+=r['at2']-2*r['a_w']*y+r['w2']*y*y
        out[mode+'_rms_s2']=math.sqrt(max(0,residual)/len(rows))
        out[mode+'_fraction_pct']=100*math.sqrt(max(0,residual)/sum(r['at2'] for r in rows))
    out['full_over_tide']=out['full_rms_s2']/out['tide_rms_s2']
    out['n']=len(rows)
    return out

def references():
    Q=SUN_RADIUS/MOON_RADIUS
    B=SUN_GM/SUN_RADIUS**3
    L=MOON_GM/MOON_RADIUS**3
    E=EARTH_GM/MOON_RADIUS**3
    return dict(Q=Q,B_s2=B,L_s2=L,E_s2=E,A_s2=E+L,matched_C_ratio=L/B,
                sun_moon_pull_ratio=B*Q/L,earth_moon_mass_ratio=E/L)


def matches(year,obs,model):
    records=[]
    for i,(a,b) in enumerate(zip(obs,obs[1:])):
        e1=a[1]-a[3]
        e2=b[1]-b[3]
        if (e1>0)==(e2>0):
            continue
        f=e1/(e1-e2)
        def interp(j):
            return unit(add(scale(a[j],1-f),b[j],f))
        alpha=(1-f)*a[1]+f*b[1]
        X=1/math.sin(alpha)
        theta=math.degrees(math.acos(dot(interp(0),interp(2))))
        when=datetime(year,1,1)+timedelta(hours=6*(i+f))
        records.append(dict(tdb_approx=when.isoformat(timespec='minutes'),
                            moon_width_relative='increasing' if e2>e1 else 'decreasing',
                            diameter_arcmin=120*math.degrees(alpha),separation_deg=theta,
                            sun_on_earth_s2=model['B_s2']/X**3,
                            moon_on_earth_s2=model['L_s2']/X**3,
                            earth_on_moon_s2=model['E_s2']/X**3))
    return records


def calibrated(obs,factor):
    return [(u,math.asin(factor*math.sin(a)),v,b) for u,a,v,b in obs]


def noisy(obs,seed,sigma_arcsec):
    rng=random.Random(seed)
    def noise():
        return rng.gauss(0,math.radians(sigma_arcsec/3600))
    return [(u,a+noise(),v,b+noise()) for u,a,v,b in obs]


def main():
    OUT.mkdir(exist_ok=True)
    data={y:sky(y) for y in [2025,2016]}
    rows={y:measures(skydata) for y,skydata in data.items()}
    model=fit(rows[2025])
    print('2025',model,flush=True)
    test=score(rows[2016],model)
    ref=references()
    print('ref',ref,'2016',test,flush=True)
    if not model['lam']:
        raise ValueError('Boundary at zero. No finite scale estimated.')
    errors={key:100*abs(model[key]/target-1) for key,target in ref.items()}
    stats=dict(fitted=model,ref=ref,error_pct=errors,tests=dict(
        scale=errors['Q']<5,connection=errors['matched_C_ratio']<5,transfer=test['full_over_tide']<1))
    print('errors',errors,'tests',stats['tests'],flush=True)
    crossings=[]
    for yr in rows:
        values=data[yr]
        mm=matches(yr,values,model)
        crossings+=mm
        ratios=[a/b for u,a,v,b in values]
        limits=[min(q['separation_deg'] for q in mm),max(q['separation_deg'] for q in mm)]
        stats[str(yr)]=dict(score=score(rows[yr],model),equal_events=len(mm),separation_range=limits,
                            width_ratio_range=[min(ratios),max(ratios)],
                            within_1pct_observations=sum(abs(r-1)<=0.01 for r in ratios),
                            observations=len(ratios))
        print(yr,stats[str(yr)],flush=True)
    save('matches.csv',crossings)
    checks={}
    for width in [3,5]:
        checks['derivative_'+str(width)]=fit(measures(data[2025],width))
    checks['other_year_refit']=fit(rows[2016])
    checks['lunar_sine_plus_1pct']=fit(measures(calibrated(data[2025],1.01)))
    for sigma in (0.001,0.1,1.0):
        checks['error_arcsec_'+str(sigma)]=fit(measures(noisy(data[2025],17,sigma)))
    stats['checks']=checks
    for name,z in checks.items():
        print(name, z.get('Q'), z.get('matched_C_ratio'))
    (OUT/'summary.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
