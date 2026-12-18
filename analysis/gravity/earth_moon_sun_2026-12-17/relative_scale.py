"""What relative radial speeds retain at a turn and between repeated tidal readings.
Uses archived distances and the previously interpolated times. No new fit.
"""
from datetime import datetime, timedelta
from math import isclose
import json
from quarter import OUT, load_table


def compare(a):
    m, s = a["moon_km"], a["sun_km"]
    vm, vs = a["moon_km_per_h"], a["sun_km_per_h"]
    return dict(tdb=a["tdb"], distance_ratio=s/m,
                signed_radial_velocity_ratio=vs/vm if vm != 0 else None,
                difference_in_fractional_rates_ppm_h=1e6*(vs/s-vm/m))


def changes(a,b):
    ds = b["sun_km"] - a["sun_km"]
    dm = b["moon_km"] - a["moon_km"]
    return dict(sun_change_km=ds, moon_change_km=dm,
                ratio_of_changes=ds/dm if dm != 0 else None)


def inspect(record):
    low = record["relationship_low"]
    result = dict(turn=compare(low))
    assert isclose(result["turn"]["distance_ratio"],
                   result["turn"]["signed_radial_velocity_ratio"],rel_tol=1e-9)
    # How robust is the speed ratio to choosing a nearby minute? Use a
    # centred slope from positions one minute either side of each sample.
    data = load_table("minute_"+low["tdb"][:10],timedelta(minutes=1))
    i = min(range(len(data)), key=lambda j:data[j][2]/data[j][1])
    nearby = []
    for j in (i-1,i,i+1):
        t,m,s = data[j]
        _,m0,s0 = data[j-1]
        _,m1,s1 = data[j+1]
        nearby.append(compare(dict(tdb=t.isoformat(timespec="minutes"),moon_km=m,sun_km=s,
                                  moon_km_per_h=(m1-m0)*30,sun_km_per_h=(s1-s0)*30)))
    result["nearest_minutes"] = nearby
    if record["crossings"]:
        a,b = record["crossings"]
        result["crossings"] = [compare(a),compare(b)]
        result["between_crossings"] = changes(a,b)
        elapsed = (record["down_minutes"]+record["up_minutes"])/60
        delta = result["between_crossings"]
        delta["elapsed_h"] = elapsed
        for body in ("sun","moon"):
            delta[body+"_mean_radial_km_h"] = delta[body+"_change_km"]/elapsed
        assert isclose(delta["ratio_of_changes"],compare(a)["distance_ratio"],rel_tol=1e-8)
        # Round to nearest available minute to expose sensitivity to the end times.
        endpoints = [datetime.fromisoformat(v["tdb"]) for v in (a,b)]
        first, last = [min(data,key=lambda x:abs(x[0]-t)) for t in endpoints]
        result["nearest_minute_endpoints"] = dict(start=first[0].isoformat(timespec="minutes"),
            end=last[0].isoformat(timespec="minutes"),
            **changes(dict(sun_km=first[2],moon_km=first[1]),dict(sun_km=last[2],moon_km=last[1])))
    return result


if __name__ == "__main__":
    previous = json.loads((OUT/"tidal_turn.json").read_text(encoding="utf8"))
    results = {k:inspect(v) for k,v in previous.items() if k.startswith("fine_")}
    report = json.dumps(results,indent=2,allow_nan=False)
    (OUT/"relative_scale.json").write_text(report+"\n",encoding="utf8")
    print(report)
