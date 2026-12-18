"""Check the proposed 1 + 1/2 + 1/4 against the Earth-centred tidal ratios. Run offline."""
import csv
from datetime import datetime, timedelta
import hashlib
import io
import json
import math
from pathlib import Path
from statistics import median

from sky import MOON_GM, SUN_GM, MOON_RADIUS, SUN_RADIUS, OUT, share, save, read, norm, dot, unit

DATA = Path(__file__).resolve().parent / "data"
TARGET = 1 + 0.5 + 0.25
FACTOR = MOON_GM / SUN_GM
Q = SUN_RADIUS / MOON_RADIUS


def load_table(name, step):
    meta = json.loads((DATA / (name + ".json")).read_text(encoding="utf8"))
    raw = (DATA / (name + ".csv")).read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == meta["sha256"]
    for body, n in [("moon", 301), ("sun", 10)]:
        text = " ".join(meta[body]["header"])
        assert f"({n})" in text and "Earth (399)" in text and "DE441" in text
    table = csv.DictReader(io.StringIO(raw.decode("ascii")))
    records = [(datetime.fromisoformat(r["tdb"]), float(r["moon_km"]), float(r["sun_km"])) for r in table]
    assert len(records) == meta["rows"]
    assert all(b[0] - a[0] == step for a,b in zip(records, records[1:]))
    return records


def ratio(m, s):
    return FACTOR * (s / m)**3


def details(t, m, s):
    r = ratio(m, s)
    return dict(tdb=t.isoformat(timespec="seconds"), moon_km=m, sun_km=s, distance_ratio=s/m,
                raw=r, signed_gap_pct=(r/TARGET-1)*100, moon_first=share(r, 1),
                width_ratio=math.asin(MOON_RADIUS/m) / math.asin(SUN_RADIUS/s),
                extra_moon_km_to_target=s*(FACTOR/TARGET)**(1/3)-m)


def interpolate(data, day):
    # Ten equally spaced daily samples around the interval. Evaluate the
    # local Lagrange polynomial for each distance separately.
    base = int(day) - 4
    assert 0 <= base <= len(data)-10
    x = day - base
    weights = []
    for j in range(10):
        w = 1.
        for k in range(10):
            if k != j:
                w *= (x-k)/(j-k)
        weights.append(w)
    return tuple(math.fsum(w * data[base+j][col] for j,w in enumerate(weights)) for col in (1,2))


def minimum(data, left, right, sign):
    def objective(day):
        return sign*ratio(*interpolate(data, day))
    for _ in range(37):
        a = left + (right-left)/3
        b = right - (right-left)/3
        if objective(a) < objective(b):
            right = b
        else:
            left = a
    return (left+right)/2


def year_stats(data, year):
    start = (datetime(year,1,1)-data[0][0]).days
    stop = (datetime(year+1,1,1)-data[0][0]).days
    assert 5 <= start < stop <= len(data)-6
    daily = {i:ratio(*data[i][1:]) for i in range(start-1,stop+2)}
    result = {"year":year}
    for field, sign in [("min", 1), ("max", -1)]:
        # Endpoints can also be extrema. At New Year, share the boundary value.
        times = [start,stop]
        for i in range(start,stop+1):
            if sign*daily[i] <= min(sign*daily[i+1], sign*daily[i-1]):
                times.append(minimum(data, max(i-1,start), min(i+1,stop), sign))
        best = min(times, key=lambda x:sign*ratio(*interpolate(data,x)))
        info = details(data[0][0]+timedelta(days=best), *interpolate(data,best))
        result.update({field+"_"+k:v for k,v in info.items()})
    return result


def describe(rows):
    years = len(rows)
    mins = [r["min_raw"] for r in rows]
    maxs = [r["max_raw"] for r in rows]
    return dict(years=years, min_raw=min(mins), max_raw=max(maxs), median_min_raw=median(mins),
                max_annual_min_raw=max(mins), min_moon_first=share(min(mins),1),
                max_moon_first=share(max(maxs),1), min_below=sum(a<TARGET for a in mins),
                reaches_ara_target=sum(a<=TARGET<=b for a,b in zip([share(r,1) for r in mins],
                                                                 [share(r,1) for r in maxs])),
                minima_within_1pct=sum(abs(r/TARGET-1)<=.01 for r in mins),
                minima_within_0_1pct=sum(abs(r/TARGET-1)<=.001 for r in mins),
                least_year=rows[mins.index(min(mins))]["year"],
                peak_year=rows[maxs.index(max(maxs))]["year"])


def verify(data, year):
    start = (datetime(year,1,1)-data[0][0]).days
    samples = [details(datetime(year,1,1)+timedelta(hours=6*i), norm(m), norm(s))
               for i,(m,s) in enumerate(zip(read(year,"moon"), read(year,"sun")))]
    err = max(abs(r["raw"]-ratio(*interpolate(data,start+i/4))) for i,r in enumerate(samples))
    assert err < 1e-6
    return dict(six_hour_low=min(samples,key=lambda r:r["raw"]), max_abs_error=err)


def main():
    OUT.mkdir(exist_ok=True)
    data = load_table("daily",timedelta(days=1))
    stats = [year_stats(data,yr) for yr in range(1960,2026)]
    extra = [r for r in stats if r["year"] not in (2016,2025)]
    save("quarter_years.csv",stats)
    result = dict(raw_target=TARGET, ara_of_target=share(TARGET,1), raw_at_ara_target=TARGET/(2-TARGET),
                  distance_ratio_at_target=(TARGET/FACTOR)**(1/3),
                  width_sine_ratio_at_target=(TARGET/FACTOR)**(1/3)/Q,
                  equal_width_raw=FACTOR*Q**3, equal_width_ara=share(FACTOR*Q**3,1),
                  all_years=describe(stats), extension=describe(extra),
                  least=min(stats,key=lambda r:r["min_raw"]),
                  closest_annual_minimum=min(stats,key=lambda r:abs(r["min_raw"]-TARGET)),
                  checks={str(y):verify(data,y) for y in (2016,2025)})
    for path in sorted(DATA.glob("fine_*.csv")):
        fine = load_table(path.stem,timedelta(minutes=10))
        samples = [details(*r) for r in fine]
        for i,(t,m,s) in enumerate(fine):
            samples[i]["abs_error"] = abs(ratio(m,s) - ratio(*interpolate(data, (t-data[0][0])/timedelta(days=1))))
        below = [r["tdb"] for r in samples if r["raw"] < TARGET]
        crossings = []
        for (t,m,s),(u,x,y) in zip(fine,fine[1:]):
            a, b = ratio(m,s), ratio(x,y)
            if (a < TARGET) != (b < TARGET):
                crossings.append((t + (u-t)*((TARGET-a)/(b-a))).isoformat(timespec="seconds"))
        best = min(samples,key=lambda a:a["raw"])
        sight = json.loads((DATA / f"sightlines_{path.stem}.json").read_text(encoding="utf8"))
        m,s = sight["moon_km"],sight["sun_km"]
        assert datetime.fromisoformat(sight["tdb"]) == datetime.fromisoformat(best["tdb"])
        assert max(abs(norm(m)-best["moon_km"]),abs(norm(s)-best["sun_km"])) < 1e-6
        best["separation_deg"] = math.degrees(math.acos(dot(unit(m),unit(s))))
        best["moon_arcmin"] = 120 * math.degrees(math.asin(MOON_RADIUS/norm(m)))
        best["sun_arcmin"] = 120 * math.degrees(math.asin(SUN_RADIUS/norm(s)))
        result["checks"][path.stem] = dict(minimum=best,
            max_abs_error=max(s["abs_error"] for s in samples),
            below_count=len(below), records=len(samples),
            first_below=below[0] if below else None, last_below=below[-1] if below else None,
            interpolated_crossing_tdb=crossings)
    print(json.dumps(result, indent=2))
    (OUT/"quarter.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf8")


if __name__=="__main__":
    main()
