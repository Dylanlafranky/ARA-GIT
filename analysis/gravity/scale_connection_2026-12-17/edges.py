"""Post-run diagnostics. Count boundary crossings and check straight-line failures."""
import csv
from datetime import datetime,timedelta
import numpy as np
import lunar as m, challenge as c

def read(name):
    return list(csv.DictReader((m.OUT/name).read_text(encoding='utf-8').splitlines()))

def boundaries():
    out=[]
    for target,folder,sources,truth in (
        ('moon','',['sun'],'moon2025'),('callisto','jupiter2025',list(c.STRENGTH),'callisto2025')):
        child=np.asarray(m.read_states(target,folder))
        q,v=child[:,0],child[:,1]
        hvec=np.cross(q,v)
        n=hvec/c.norm(hvec)[:,None]
        r=c.norm(q)
        samples=read(truth+'_challenge_6h.csv')
        observed=np.array([float(z['actual']) for z in samples])
        switch=lambda a:np.sign(a[1:])!=np.sign(a[:-1])
        hchange=switch(observed)
        circle_change=switch(np.array([float(z['sum_circle']) for z in samples]))
        if target=='callisto':
            assert int(sum(circle_change & hchange))==368 and int(sum(circle_change))==369
        for k in sources:
            vec=np.asarray(m.read_states(k,folder))
            s=vec[:,0]
            R=c.norm(s)
            x=2*R/(R+c.norm(s-q))
            y=1+c.dot(n,np.cross(q,s))/(r*R)
            ratio=r/(2*R)
            assert np.all(x[ratio>1]<1)
            # Use JPL positions projected to each interval's centre via the *starting* velocities.
            # Compare y reversals between consecutive predicted midpoints to h reversals.
            mid_s=s[:-1]+10800*vec[:-1,1]
            mid_q=q[:-1]+10800*v[:-1]
            mid_y=c.dot(n[:-1],np.cross(mid_q,mid_s))
            mid_flip=switch(mid_y)
            both=mid_flip & hchange
            out.append(dict(child=target,source=k,min_r_over_2R=min(ratio),max_r_over_2R=max(ratio),
                            xmin=min(x),xmax=max(x),x_switches=int(sum(switch(x-1))),
                            y_switches=int(sum(switch(y-1))),mid_y_switches=int(sum(mid_flip)),
                            h_switches=int(sum(hchange)),aligned_mid_y_h=int(sum(both)),
                            circle_switches=int(sum(circle_change)),aligned_circle_h=int(sum(circle_change & hchange)),
                            y_only=int(sum(mid_flip & ~hchange)),h_only=int(sum(hchange & ~mid_flip))))
            if k=='io':
                a=np.where(mid_flip)[0]
                b=np.where(hchange)[0]
                offsets=[]
                nearest_indices=[]
                for j in a:
                    near=b[np.argmin(abs(b-j))]
                    nearest_indices.append(near)
                    offsets.append(dict(io_midpoint_change_tdb=(m.EPOCH+timedelta(hours=6*int(j+1))).isoformat(timespec='minutes'),
                                        nearest_h_change_offset_hours=6*(int(near)-int(j))))
                assert np.array_equal(nearest_indices,b)
                m.save_csv('io_timing.csv',offsets)
    m.save_csv('cut_boundaries.csv',out)
    print('Boundaries',[(r['source'],r['x_switches'],r['y_switches'],r['aligned_mid_y_h']) for r in out])

def line_failure():
    times=np.arange(0,1461-12,12)
    full={k:np.array(m.read_states(k,'jupiter2025')) for k in ['callisto']+list(c.STRENGTH)}
    target=full['callisto'][times]
    sources={k:full[k][times] for k in c.STRENGTH}
    duration=72*3600
    events=read('callisto2025_challenge_72h.csv')
    actual=np.array([float(row['actual']) for row in events])
    minima=[]
    for k,vector in sources.items():
        gap=vector[:,0]-target[:,0]
        dv=vector[:,1]-target[:,1]
        moment=np.clip(-c.dot(gap,dv)/c.dot(dv,dv),0,duration)
        distance=c.norm(gap+moment[:,None]*dv)
        j=np.argmin(distance)
        span=slice(times[j],times[j]+13)
        reference=c.norm(full[k][span,0]-full['callisto'][span,0])
        minima.append(dict(source=k,start=events[j]['start_tdb'],hours_to_closest=moment[j]/3600,
                           line_min_km=distance[j],min_of_13_saved_JPL_samples_km=min(reference)))
    m.save_csv('line_minima.csv',minima)
    sq=[]
    before=None
    for n in (48,96,192,384,768,1536,3072):
        estimate=sum(c.average(target,sources,duration,'line',n)[0].values())
        sq.append(dict(panels=n,hits=int(sum(estimate*actual>0)),n=len(actual),
                       mae=float(np.mean(abs(estimate-actual))),
                       max_change='' if before is None else float(max(abs(estimate-before)))))
        before=estimate
    m.save_csv('line_refinement.csv',sq)
    print('Three-day line integration, MAE with 48 and 3072 panels:',sq[0]['mae'],sq[-1]['mae'])

if __name__=='__main__':
    boundaries()
    line_failure()
