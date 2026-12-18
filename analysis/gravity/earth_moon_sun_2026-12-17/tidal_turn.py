"""Retrospective comparison of the relationship's turn with the Moon's turn.
Run after quarter.py. The additive reference does not enter either turning time.
"""
import csv
import json
from datetime import timedelta
from quarter import DATA, OUT, TARGET, load_table, ratio

STEP = timedelta(minutes=10)


def cubic(values, i, t):
    """Interpolate samples i-1 to i+2. Return value and derivative per hour at i+t."""
    origin = values[i]
    a, b, c = (values[k]-origin for k in (i-1, i+1, i+2))
    p = (a+b)/2
    q = (c-3*b-a)/6
    v = (b-a)/2-q
    return origin + t*(v+t*(p+t*q)), 6*(v+t*(2*p+3*t*q))


def roots(fn, n):
    # Return sample indices plus fractional offsets.
    found = []
    for i in range(1, n-2):
        if (fn(i,0) < 0) == (fn(i,1) < 0):
            continue
        lo, hi = 0., 1.
        negative = fn(i,0) < 0
        for _ in range(40):
            t = (lo+hi)/2
            if (fn(i,t) < 0) == negative:
                lo = t
            else:
                hi = t
        found.append(i+(lo+hi)/2)
    return found


def quadratic_min(series):
    i = series.index(min(series))
    assert 0 < i < len(series)-1
    a, b = series[i-1]-series[i], series[i+1]-series[i]
    return i + (a-b)/(2*(a+b))


def inspect(path):
    rows = load_table(path.stem,STEP)
    times, moon, sun = zip(*rows)
    n = len(rows)
    def rates(i,t):
        m, dm = cubic(moon,i,t)
        s, ds = cubic(sun,i,t)
        return dm/m, ds/s
    def slope(i,t):
        lunar, solar = rates(i,t)
        return solar-lunar
    def departure(i,t):
        return ratio(cubic(moon,i,t)[0],cubic(sun,i,t)[0])-TARGET
    def point(index):
        i = int(index)
        t = index-i
        m, dm = cubic(moon,i,t)
        s, ds = cubic(sun,i,t)
        r = ratio(m,s)
        return dict(tdb=(times[0]+STEP*index).isoformat(timespec="seconds"),
                    r=r, offset=r-TARGET, moon_km=m,sun_km=s,moon_km_per_h=dm,sun_km_per_h=ds,
                    moon_ppm_per_h=1e6*dm/m,sun_ppm_per_h=1e6*ds/s)
    turn, = roots(slope,n)
    far, = roots(lambda i,t:cubic(moon,i,t)[1],n)
    lo = point(turn)
    assert abs(lo["moon_ppm_per_h"]-lo["sun_ppm_per_h"])<1e-8
    assert lo["r"] <= min(ratio(m,s) for m,s in zip(moon,sun))
    assert point(far)["moon_km"] >= max(moon)
    cross = roots(departure,n)
    # Independent interpolation of the tabulated ratio and distance as two parabolas.
    a = quadratic_min([ratio(m,s) for m,s in zip(moon,sun)])
    b = quadratic_min([-m for m in moon])
    gap = (turn-far)*STEP.total_seconds()
    gap_check = (a-b)*STEP.total_seconds()
    assert abs(gap-gap_check)<1
    result = dict(relationship_low=lo, lunar_distance_high=point(far),
                  low_minus_lunar_high_s=gap, quadratic_gap_s=gap_check,
                  crossings=[point(x) for x in cross])
    if cross:
        first, last = cross
        assert first < turn < last
        result.update(down_minutes=(turn-first)*10,up_minutes=(last-turn)*10)
    # Use direct one-minute positions for a separate cadence check, no interpolation.
    day = (times[0]+STEP*turn).date()
    short = load_table(f"minute_{day}", timedelta(minutes=1))
    low = min(short,key=lambda v:ratio(*v[1:]))
    high = max(short,key=lambda v:v[1])
    for predicted, direct in [(turn,low), (far,high)]:
        assert abs((times[0]+STEP*predicted-direct[0]).total_seconds()) <= 31
    result["minute_samples"] = dict(
        ratio_low_tdb=low[0].isoformat(timespec="minutes"), ratio_low=ratio(*low[1:]),
        moon_farthest_tdb=high[0].isoformat(timespec="minutes"), moon_farthest_km=high[1],
        difference_minutes=(low[0]-high[0]).total_seconds()/60,
        below_count=sum(ratio(m,s)<TARGET for _,m,s in short))
    return result


def main():
    result = {p.stem:inspect(p) for p in sorted(DATA.glob("fine_*.csv"))}
    with (OUT/"quarter_years.csv").open(encoding="utf8") as f:
        annual = list(csv.DictReader(f))
    r = next(v for v in annual if v["year"]=="1996")
    result["1996_among_annual_ratio_lows"] = dict(
        years=len(annual),
        earth_sun_nearest_rank=1+sum(float(v["min_sun_km"])<float(r["min_sun_km"]) for v in annual),
        earth_moon_farthest_rank=1+sum(float(v["min_moon_km"])>float(r["min_moon_km"]) for v in annual))
    text = json.dumps(result,indent=2,allow_nan=False)
    (OUT/"tidal_turn.json").write_text(text+"\n",encoding="utf8")
    print(text)


if __name__ == "__main__":
    main()
