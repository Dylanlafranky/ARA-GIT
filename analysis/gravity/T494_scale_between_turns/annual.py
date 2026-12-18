"""Apply the unchanged lunar offset update to the older, coarser solar and lunar records."""
import hashlib
import json
from datetime import datetime,timedelta

import numpy as np
from numpy.linalg import norm
from scipy.interpolate import CubicHermiteSpline

from lunar_offset import reconstruct
from moon import nearest_root
from motion import HERE, write

ARCHIVE=HERE.parent/"scale_connection_2026-12-17"/"data"


def read(year,body,cols):
    directory=ARCHIVE/("earth2016" if year==2016 else "")
    filename=directory/(body+".csv")
    manifest=json.loads((directory/"horizons.json").read_text(encoding="utf8"))[body]
    assert hashlib.sha256(filename.read_bytes().replace(b"\r\n",b"\n")).hexdigest() == manifest["sha256"]
    return np.loadtxt(filename,delimiter=",",skiprows=1,usecols=cols)


def predict(year):
    m=read(year,"moon",(0,4,5,6))
    s=read(year,"sun",(0,1,2,3,4,5,6))
    assert np.array_equal(m[:,0],s[:,0]) and np.all(np.diff(m[:,0])==.25)
    v=m[:,1:]
    speed=norm(v,axis=1)
    minima=np.flatnonzero((speed[1:-1]<speed[:-2])&(speed[1:-1]<=speed[2:]))+1
    results=[]
    for i in minima:
        day=str(datetime(year,1,1)+timedelta(hours=int(i)*6))
        if min(i,len(m)-1-i)<36:
            results.append(dict(year=year,centre=day,index=i,days=0,status="edge"))
            continue
        for days in (3,9):
            b=days*4
            times=21600.*np.arange(2*b+1)
            sub=slice(i-b,i+b+1)
            iterations=reconstruct(day,times,v[sub],times,-s[sub,4:],-s[sub,1:4])
            row=dict(year=year,centre=day,index=i,days=days,status=iterations[-1]["status"])
            if iterations[0]["status"]=="ok":
                row.update(initial_km=iterations[0]["estimated_high_km"])
            if iterations[-1]["status"]=="ok":
                assert iterations[-1]["iteration"]==4
                row.update(final_km=iterations[-1]["estimated_high_km"],scale=iterations[-1]["estimated_ratio"],
                           delta_min=iterations[-1]["ratio_minus_high_min"])
            results.append(row)
    return results


def score(year,predictions):
    m=read(year,"moon",(0,1,2,3,4,5,6))
    s=read(year,"sun",(0,1,2,3,4,5,6))
    t=np.arange(len(m))*21600.
    r=CubicHermiteSpline(t,m[:,1:4],m[:,4:])
    S=CubicHermiteSpline(t,s[:,1:4],s[:,4:])
    rows=[]
    for row in predictions:
        result=row.copy()
        if row["status"]!="edge":
            j=row["index"]
            window=t[j-36:j+37]
            high=nearest_root(window,lambda z:r(z) @ r(z,1),t[j])
            assert norm(r(high)) > max(norm(r(high-600)),norm(r(high+600)))
            ratio=nearest_root(window,lambda z:S(z)@S(z,1)/norm(S(z))**2-r(z)@r(z,1)/norm(r(z))**2,high)
            length=norm(r(high))
            result.update(reference_km=length,scale_reference=norm(S(ratio))/norm(r(ratio)),
                          delta_reference_min=(ratio-high)/60)
            for key in ("initial","final"):
                if key+"_km" in row:
                    result[key+"_err_pct"]=100*(row[key+"_km"]/length-1)
            if "final_km" in row:
                result["scale_err_pct"]=100*(row["scale"]/result["scale_reference"]-1)
                result["delta_err_s"]=60*(row["delta_min"]-result["delta_reference_min"])
        rows.append(result)
    return rows


def run():
    predictions={y:predict(y) for y in (2016,2025)}
    return [r for year,rows in predictions.items() for r in score(year,rows)]


if __name__=="__main__":
    rows=run()
    write("annual.csv",rows)
    for row in rows:
        if row["days"]!=3 or row["status"]=="ok":
            print(row["centre"],row["days"],row["status"],
                  *[round(float(row.get(k,np.nan)),6) for k in ("initial_err_pct","final_err_pct","scale_err_pct","delta_err_s")])

