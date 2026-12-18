"""Exploratory rereading of Earth-centred ranges and T478. Run offline after quarter.py."""
from collections import defaultdict
from datetime import timedelta
from hashlib import sha256
import csv
import io
import json
from math import isclose, sqrt

from quarter import FACTOR, OUT, TARGET, load_table, ratio

Q = (TARGET / FACTOR)**(1/3)
STEP_H = 10 / 60


def local_curve(three, value):
    """Three equally spaced samples. Centre time is zero, in hours."""
    before,now,after = (value(*r[1:]) for r in three)
    v = (after-before)/(2*STEP_H)
    a = (after-2*now+before)/STEP_H**2
    return now,v,a


def crossing_times(three, value, lo, hi, curved):
    now, v, a = local_curve(three, value)
    centre = three[1][0]
    if not curved or a == 0:
        # Match both end samples by a straight line.
        start_value = value(*three[-1][1:])
        offsets = [] if not v else [STEP_H-start_value/v]
    else:
        disc = v*v-2*a*now
        offsets = [] if disc<0 else sorted({(-v+k*sqrt(disc))/a for k in [-1,1]})
    times = [centre+timedelta(hours=u) for u in offsets]
    return [t for t in times if lo<t<=hi]


def gap(m,s):
    return s/Q-m


def tidal_offset(m,s):
    return ratio(m,s)-TARGET


def reference(rows):
    actual=[]
    for (t,m,s),(u,n,z) in zip(rows,rows[1:]):
        f,g = tidal_offset(m,s),tidal_offset(n,z)
        if (f<0)!=(g<0):
            actual.append(t+(u-t)*(f/(f-g)))
    return actual


def replay(day, start=0):
    data = load_table("minute_"+day,timedelta(minutes=1))
    three = [data[start+i] for i in [0,10,20]]
    lo = data[0][0] if start else three[-1][0]
    hi = data[-1][0]
    linear = crossing_times(three,gap,lo,hi,False)
    quadratic = crossing_times(three,gap,lo,hi,True)
    alt = crossing_times(three,tidal_offset,lo,hi,True)
    actual = [t for t in reference(data) if lo<t<=hi]
    def entries(seq):
        return [t.isoformat(timespec="seconds") for t in seq]
    def errors(seq):
        if len(seq)!=len(actual):
            return None
        return [(t-u).total_seconds()/60 for t,u in zip(seq,actual)]
    return dict(input_tdb=entries([r[0] for r in three]),
                gap_km_speed_km_h_acceleration_km_h2=local_curve(three,gap),
                linear=entries(linear), quadratic=entries(quadratic),
                quadratic_tidal_offset=entries(alt), reference=entries(actual),
                quadratic_errors_min=errors(quadratic), tidal_offset_errors_min=errors(alt))


def springs():
    base=OUT.parents[2]/"coupled_springs"/"T478_spring_handover"/"results"
    data=(base/"work_scores.csv").read_bytes().replace(b"\r\n",b"\n")
    expected=next(x.split()[0] for x in (base/"SHA256SUMS.txt").read_text().splitlines()
                  if x.endswith("  work_scores.csv"))
    assert sha256(data).hexdigest()==expected
    groups=defaultdict(list)
    for r in csv.DictReader(io.StringIO(data.decode("utf8"))):
        m,w,q1,q2,v1,v2,f,p1,p2,u=map(float,[r[k] for k in
            "mass_kg omega_rad_s q1_m q2_m v1_m_s v2_m_s F_peak_N P1_at_peak_W P2_at_peak_W U_peak_J".split()])
        # Same equations and laboratory frame as score.py, lines 103-107.
        a1,a2=-w*w*q1+f/m, -w*w*q2-f/m
        assert isclose(p1,f*v1,abs_tol=1e-13) and isclose(p2,-f*v2,abs_tol=1e-13)
        groups[r["case"],r["kind"],r["sign"]].append(dict(
            id=r["id"], extension_m=q2-q1, relative_speed_m_s=v2-v1,
            left_a_m_s2=a1,right_a_m_s2=a2,relative_a_m_s2=a2-a1,storage_J=u,
            common_velocity_m_s=(v1+v2)/2,left_power_W=p1,right_power_W=p2))
    count=0
    for group in groups.values():
        assert len(group)==3
        same=all(len({r[k] for r in group})==1 for k in
                 ["extension_m","relative_speed_m_s","left_a_m_s2","right_a_m_s2","storage_J"])
        powers=sorted(r["left_power_W"] for r in group)
        if same and powers[0]<0 and powers[1]==0 and powers[2]>0:
            count+=1
    return dict(groups=len(groups),same_kinematics_different_power=count,
        example=next(g for g in groups.values() if any(r["id"]=="R246" for r in g)))


if __name__=="__main__":
    days=["1965-01-02","1996-01-05","2008-12-26"]
    result=dict(distance_ratio=Q,early={d:replay(d) for d in days},
                first_known_low_check=replay(days[1],11*60+20),spring=springs())
    text=json.dumps(result,indent=2,allow_nan=False)
    (OUT/"motion_readings.json").write_text(text+"\n",encoding="utf8")
    print(text)
