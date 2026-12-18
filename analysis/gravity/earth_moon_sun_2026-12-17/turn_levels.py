"""Offline replay of VELOCITY_PLAN.md. Python 3.10+, standard library."""
import csv
from datetime import timedelta, datetime
import json
from math import hypot
from statistics import median

from velocity_triangle import calibration, states, HERE
from quarter import load_table, FACTOR, TARGET

OUT = HERE / "results"
DAY = timedelta(days=1)


def joined_ranges():
    old = load_table('daily_1930_1959', DAY)
    recent = load_table('daily', DAY)
    n = (old[-1][0] - recent[0][0]).days + 1
    assert n == 37 and old[-n:] == recent[:n]
    return old[:-n] + recent


def poly(data, i, col):
    """Ten-sample interpolant and derivative in km and km per step about sample i."""
    # Newton coefficients on nodes -4,...,5. Subtract a constant for conditioning.
    centre = data[i][col]
    row = [data[i+j][col] - centre for j in range(-4, 6)]
    coeff = [row[0]]
    for n in range(1, 10):
        row = [(b-a)/n for a, b in zip(row, row[1:])]
        coeff.append(row[0])

    def evaluate(t):
        value, slope = coeff[-1], 0.0
        for k in range(8, -1, -1):
            dx = t + 4 - k
            slope = value + dx*slope
            value = coeff[k] + dx*value
        return centre + value, slope
    return evaluate


def turning_points(data, kind):
    """Find turns using distance and its signed rate only. Times in TDB."""
    def metric(row):
        _, m, s = row
        return {'lunar_far': -m, 'solar_near': s, 'ratio_low': s/m}[kind]

    values = list(map(metric, data))
    points = []
    for i in range(4, len(data)-5):
        if not values[i-1] > values[i] <= values[i+1]:
            continue
        moon, sun = poly(data, i, 1), poly(data, i, 2)

        def rate(t):
            m, vm = moon(t)
            s, vs = sun(t)
            return {'lunar_far': -vm/m, 'solar_near': vs/s, 'ratio_low': vs/s-vm/m}[kind]

        lo, hi = -1, 1
        assert rate(lo) < 0 < rate(hi)
        for _ in range(40):
            middle = (lo + hi)/2
            if rate(middle) < 0:
                lo = middle
            else:
                hi = middle
        x = (lo + hi)/2
        m, vm = moon(x)
        s, vs = sun(x)
        assert abs(rate(x)) < 1e-12
        points.append((data[i][0]+x*DAY, m, s, vm/24, vs/24))
    return points


def vector_check(data, year):
    """Compare the interpolated distances and radial speeds with archived vectors."""
    i0 = (datetime(year, 1, 1) - data[0][0]).days
    out = {}
    for body, col in [('moon', 1), ('sun', 2)]:
        dr, dv = [], []
        for k, (r, v) in enumerate(states(year, body)):
            m, u = poly(data, i0+k//4, col)((k % 4)/4)
            dr.append(abs(m - hypot(*r)))
            dv.append(abs(u/24 - sum(x*y for x, y in zip(r, v))/hypot(*r)*3600))
        out[body] = dict(max_km=max(dr), max_km_h=max(dv), epochs=len(dr))
    return out


def samples(data):
    lows = turning_points(data, 'ratio_low')
    near = turning_points(data, 'solar_near')
    far = turning_points(data, 'lunar_far')
    events = []
    for kind, series in [('ratio_low', lows), ('lunar_far', far)]:
        events.extend((row[0].year, kind, row, None) for row in series
                      if 1930 <= row[0].year <= 2025)
    for year in range(1930, 2026):
        # Associate each solar near point with the New Year around which it occurs.
        first = datetime(year, 1, 1)
        neighbours = [p for p in near if abs(p[0]-first) < 25*DAY]
        assert len(neighbours) == 1, (year, neighbours)
        solar = neighbours[0]
        lunar = min(far, key=lambda p: abs(p[0]-solar[0]))
        assert abs(lunar[0]-solar[0]) < 18*DAY
        events.append((year, 'paired', lunar, solar))
        # Match quarter.py's convention of including both New Year boundaries.
        possible = [p for p in lows if p[0].year == year]
        for boundary in (first, datetime(year+1, 1, 1)):
            i = (boundary-data[0][0]).days
            _, m, s = data[i]
            possible.append((boundary, m, s, poly(data, i, 1)(0)[1]/24,
                             poly(data, i, 2)(0)[1]/24))
        best = min(possible, key=lambda p: p[2]/p[1])
        events.append((year, 'annual_low', best, None))
    return events


def readings(events, factor):
    rows = []
    for year, kind, (t, m, s, vm, vs), solar in events:
        q = (s/m)**3
        # Post hoc geometric comparison of extrema observed at different times.
        combined = factor*(solar[2]/m)**3 if solar else None
        rows.append(dict(year=year, event=kind, tdb=t.isoformat(timespec='seconds'),
                         moon_km=m, sun_km=s, moon_km_h=vm, sun_km_h=vs,
                         sun_near_tdb=solar[0].isoformat(timespec='seconds') if solar else None,
                         sun_near_km=solar[2] if solar else None,
                         gap_days=(t-solar[0])/DAY if solar else None,
                         from_motion=factor*q, reference=FACTOR*q,
                         separate_extremes=combined,
                         gap_contribution=factor*q-combined if solar else None))
    return rows


def describe(rows, field):
    if not rows:
        return {'n': 0}
    nums = [p[field] for p in rows]
    errors = [abs(x - TARGET) for x in nums]
    return dict(n=len(rows), smallest=min(nums), median=median(nums), largest=max(nums),
                median_abs_error=median(errors),
                within_1pct=sum(a <= TARGET*0.01 for a in errors),
                within_0_1pct=sum(a <= TARGET*0.001 for a in errors),
                below=sum(x < TARGET for x in nums))


def paired(rows):
    return sorted((p for p in rows if p['event'] == 'paired'), key=lambda p: abs(p['gap_days']))


def summary(rows, field):
    pairs = paired(rows)
    middle = len(pairs)//2
    near, far = pairs[:middle], pairs[middle:]
    stats = {kind: describe([p for p in rows if p['event'] == kind], field)
             for kind in ('ratio_low', 'annual_low', 'lunar_far', 'paired')}
    stats['gap_closer_half'] = describe(near, field)
    stats['gap_farther_half'] = describe(far, field)
    stats['gap_at_most_day'] = describe([p for p in pairs if abs(p['gap_days']) <= 1], field)
    stats['closer_pair_misses_more'] = sum(abs(a[field]-TARGET) > abs(b[field]-TARGET)
                                           for a in near for b in far)
    stats['cross_half_comparisons'] = len(near)*len(far)
    return stats


def evaluate(recent, extra, field):
    constant = median(p[field] for p in paired(recent))
    held = [p[field] for p in paired(extra)]
    return dict(development=summary(recent, field), additional=summary(extra, field),
                constant_from_development=constant,
                constant_median_abs_error=median(abs(x-constant) for x in held),
                landmark_median_abs_error=median(abs(x-TARGET) for x in held),
                landmark_closer_count=sum(abs(x-TARGET) < abs(x-constant) for x in held))


def finer_check(event, name, factor):
    """Post hoc check at the time obtained from the coarser grid. Do not retime it."""
    t, m, s, vm, vs = event
    step = timedelta(minutes=10)
    fine = load_table(name, step)
    i = min(range(len(fine)), key=lambda j: abs(fine[j][0]-t))
    moon, sun = poly(fine, i, 1), poly(fine, i, 2)

    def read(offset_seconds):
        x = (t+timedelta(seconds=offset_seconds)-fine[i][0])/step
        mm, u = moon(x)
        ss, v = sun(x)
        return dict(moon_km_h=u*6, sun_km_h=v*6, distance_ratio=ss/mm,
                    radial_velocity_ratio=v/u, distance_reading=factor*(ss/mm)**3,
                    turn_formula_applied_to_velocities=factor*(v/u)**3)

    series = [(t0, FACTOR*(s0/m0)**3) for t0, m0, s0 in fine]
    tmin, rmin = min(series, key=lambda item: item[1])
    crossings = []
    for (a, p), (b, q) in zip(series, series[1:]):
        if (p < TARGET) != (q < TARGET):
            crossings.append(a+(b-a)*((TARGET-p)/(q-p)))
    assert len(crossings) == 2 and crossings[0] < t < crossings[1]
    assert abs(rmin - FACTOR*(s/m)**3) < 1e-6
    return dict(daily_turn_tdb=t.isoformat(), distance_ratio=s/m,
                radial_velocity_ratio=vs/vm, from_motion=factor*(s/m)**3,
                fractional_rate_ppm_h=1e6*vs/s,
                finer_grid=name, reference_min_sample_tdb=tmin.isoformat(),
                reference_min_sample=rmin, samples_below=sum(v < TARGET for _, v in series),
                reference_crossing_tdb=[a.isoformat() for a in crossings],
                hours_below=(crossings[1]-crossings[0]).total_seconds()/3600,
                ten_minute_interpolation={str(k): read(k) for k in [-1, 0, 1]})


def main():
    fit = calibration()
    frozen = fit['fit_2016']['factor']
    data = joined_ranges()
    events = samples(data)
    rows = readings(events, frozen)
    recent = [r for r in rows if r['year'] >= 1960]
    extra = [r for r in rows if r['year'] < 1960]
    assert not {p['tdb'] for p in paired(recent)} & {p['tdb'] for p in paired(extra)}
    with (OUT/'quarter_years.csv').open(encoding='utf8') as f:
        old = {int(z['year']): float(z['min_raw']) for z in csv.DictReader(f)}
    err = max(abs(p['reference']-old[p['year']]) for p in recent if p['event']=='annual_low')
    assert err < 1e-6
    # Additional diagnostic chosen after identifying the two dips in the daily series.
    checks = {1930: 'check_1930', 1996: 'fine_1996-01-05'}
    dips = [p for _, kind, p, _ in events if kind == 'ratio_low' and FACTOR*(p[2]/p[1])**3 < TARGET]
    assert [p[0].year for p in dips] == list(checks)
    finer = {p[0].year: finer_check(p, checks[p[0].year], frozen) for p in dips}
    offsets = [p['gap_contribution'] for p in paired(rows)]
    assert min(offsets) >= 0
    report = dict(calibration=fit, reference_factor=FACTOR,
                  factor_error_pct=(frozen/FACTOR-1)*100, previous_annual_max_error=err,
                  interpolation={y: vector_check(data, y) for y in [2016, 2025]},
                  landmark=TARGET, from_motion=evaluate(recent, extra, 'from_motion'),
                  reference=evaluate(recent, extra, 'reference'),
                  after_inspection=dict(finer=finer, gap_contribution=dict(
                      n=len(offsets), minimum=min(offsets), median=median(offsets),
                      maximum=max(offsets))))
    with (OUT/'turn_levels.csv').open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(sorted(rows, key=lambda row: (row['year'], row['tdb'], row['event'])))
    raw = json.dumps(report, indent=2, allow_nan=False)
    (OUT/'turn_levels.json').write_text(raw+'\n', encoding='utf8')
    print(raw)


if __name__ == '__main__':
    main()
