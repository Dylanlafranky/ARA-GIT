"""Test what the two Earth-centred legs leave out of the Sun-Earth-Moon triangle.
Offline, after tidal_turn.py. Use geometric centre distances and point-mass contributions.
"""
import csv
import hashlib
import io
import json
import math
from datetime import datetime, timedelta

from quarter import DATA, OUT, TARGET, load_table, ratio
from sky import SUN_GM, MOON_GM, EARTH_GM, norm, add, dot, unit, scale
from tidal_turn import STEP, cubic, roots


def third(stem, step):
    path = DATA / f"third_{stem}.csv"
    meta = json.loads(path.with_suffix(".json").read_text(encoding="utf8"))
    raw = path.read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == meta["sha256"]
    header = " ".join(meta["header"])
    assert all(s in header for s in ["Moon (301)", "Sun (10)", "DE441", "KM-S", "ICRF"])
    rows = [(datetime.fromisoformat(r["tdb"]),float(r["sun_moon_km"]))
            for r in csv.DictReader(io.StringIO(raw.decode("ascii")))]
    assert len(rows) == meta["rows"]
    assert all(t2-t1 == step for (t1,_),(t2,_) in zip(rows,rows[1:]))
    return rows


def diagnostics(m,s,z):
    # S and M are from Earth. Positive means assisting mutual attraction along S-M.
    cos_theta = (s*s+m*m-z*z)/(2*m*s)
    theta = math.acos(cos_theta)
    earth_inward = EARTH_GM*((s-m*cos_theta)/s**2 - (s*cos_theta-m)/m**2)/z
    mutual = (SUN_GM+MOON_GM)/z**2
    # Solar field at the Moon minus solar field at Earth, in lunar radial axes.
    radial = SUN_GM*((s*cos_theta-m)/z**3 - cos_theta/s**2)
    transverse = SUN_GM*math.sin(theta)*(s/z**3 - 1/s**2)
    return dict(earth_angle_deg=math.degrees(theta),
                fraction_of_allowed_separation=(z-(s-m))/(2*m),
                short_of_opposition_km=s+m-z,
                earth_contribution_inward_mm_s2=earth_inward*1e6,
                mutual_attraction_mm_s2=mutual*1e6,
                earth_inward_pct_of_mutual=100*earth_inward/mutual,
                differential_solar_pct_of_sun_at_earth=100*math.hypot(radial,transverse)/(SUN_GM/s**2))


def check_vectors(stem,times,third_range):
    view = json.loads((DATA/f"sightlines_fine_{stem}.json").read_text(encoding="utf8"))
    i = times.index(datetime.fromisoformat(view["tdb"]))
    s,m = view["sun_km"],view["moon_km"]
    z = add(s,m,-1)
    assert abs(norm(z)-third_range[i]) < 1e-5
    vals = diagnostics(norm(m),norm(s),third_range[i])
    def field(v,gm):
        return scale(v,gm/norm(v)**3)
    earth = add(field(m,EARTH_GM),field(s,EARTH_GM),-1)
    earth_inward = -dot(earth,unit(z))
    solar_difference = norm(add(field(z,SUN_GM),field(s,SUN_GM),-1))
    assert abs(vals["earth_contribution_inward_mm_s2"] - 1e6*earth_inward)<1e-8
    assert abs(vals["differential_solar_pct_of_sun_at_earth"] -
               100*solar_difference/norm(field(s,SUN_GM)))<1e-8


def window(stem,prior):
    times,m,s = zip(*load_table("fine_"+stem,STEP))
    stamps,z = zip(*third(stem,STEP))
    assert times == stamps
    check_vectors(stem, times, z)
    def slope(i,t):
        a,da = cubic(m,i,t)
        b,db = cubic(s,i,t)
        return db/b-da/a
    def at(x):
        i = int(x)
        t = x-i
        a,da = cubic(m,i,t)
        b,db = cubic(s,i,t)
        c,dc = cubic(z,i,t)
        vals = diagnostics(a,b,c)
        # Differentiate c^2 = a^2 + b^2 - 2ab cos(theta).
        theta = math.radians(vals["earth_angle_deg"])
        omega = (c*dc-a*da-b*db+(a*db+b*da)*math.cos(theta))/(a*b*math.sin(theta))
        return dict(tdb=(times[0]+STEP*x).isoformat(timespec="seconds"),
                    moon_km=a, sun_km=b, sun_moon_km=c, tidal_ratio=ratio(a,b),
                    moon_ppm_h=1e6*da/a, sun_ppm_h=1e6*db/b, sun_moon_ppm_h=1e6*dc/c,
                    sun_moon_km_h=dc, angle_deg_h=math.degrees(omega), **vals)
    low, = roots(slope,len(times))
    measure = at(low)
    assert abs(measure["tidal_ratio"]-prior["relationship_low"]["r"]) < 1e-11
    assert abs(measure["sun_ppm_h"]-measure["moon_ppm_h"]) < 1e-8
    gap = measure["sun_moon_ppm_h"] - measure["sun_ppm_h"]
    direct_extrema = []
    for x in roots(lambda i,t:cubic(z,i,t)[1],len(times)):
        event=at(x)
        event["kind"]="maximum" if cubic(z,int(x),0)[1]>0 else "minimum"
        event["hours_after_ratio_low"]=(x-low)*STEP.total_seconds()/3600
        direct_extrema.append(event)
    crossings=roots(lambda i,t:ratio(cubic(m,i,t)[0],cubic(s,i,t)[0])-TARGET,len(times))
    pairs=[at(x) for x in crossings]
    result = dict(at_ratio_low=measure,third_minus_solar_ppm_h=gap,
                  sun_moon_extrema=direct_extrema, crossings=pairs)
    if pairs:
        a,b = pairs
        # A fixed triangle shape would make all three distances grow in proportion.
        factor=b["sun_km"]/a["sun_km"]
        assert abs(factor-b["moon_km"]/a["moon_km"])<1e-12
        angle0=math.radians(a["earth_angle_deg"])
        side_from_old_angle=math.hypot(b["sun_km"]-b["moon_km"]*math.cos(angle0),
                                       b["moon_km"]*math.sin(angle0))
        assert abs(side_from_old_angle-a["sun_moon_km"]*factor)<1e-5
        result["between_crossings"] = dict(earth_legs_factor=factor,
            predicted_third_change_if_similar_km=a["sun_moon_km"]*(factor-1),
            actual_third_change_km=b["sun_moon_km"]-a["sun_moon_km"],
            angle_effect_at_final_ranges_km=b["sun_moon_km"]-side_from_old_angle,
            angle_change_deg=b["earth_angle_deg"]-a["earth_angle_deg"])
    return result


if __name__=="__main__":
    previous=json.loads((OUT/"tidal_turn.json").read_text(encoding="utf8"))
    report={k[5:]:window(k[5:],v) for k,v in previous.items() if k.startswith("fine_")}
    year=third("1996_hourly",timedelta(hours=1))
    assert len(year)==366*24+1 and year[0][0]==datetime(1996,1,1)
    hourly = dict(year)
    for t,km in third("1996-01-05",STEP)[::6]:
        assert abs(km-hourly[t]) < 1e-5
    high=max(year[:-1],key=lambda p:p[1])
    report["1996_highest_hourly_sample"]=dict(tdb=high[0].isoformat(timespec="minutes"),sun_moon_km=high[1])
    text=json.dumps(report,indent=2,allow_nan=False)
    (OUT/"triangle.json").write_text(text+"\n",encoding="utf8")
    print(text)
