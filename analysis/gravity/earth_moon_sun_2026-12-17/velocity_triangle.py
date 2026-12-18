"""Infer the solar and lunar gravitational parameters from changes of r cross v.

Only vectors, sample times and the Newtonian three-body form enter the fit.
The reference constants and the proposed landmark are not used here.
"""
from datetime import date
from pathlib import Path
from math import fsum, hypot, sqrt
import csv
import hashlib
import io
import json


HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'scale_connection_2026-12-17' / 'data'
DAY = 86400


def states(year, body):
    root = {2016: DATA / 'earth2016', 2025: DATA}[year]
    meta = json.loads((root / 'horizons.json').read_text(encoding='utf8'))[body]
    payload = (root / (body + '.csv')).read_bytes().replace(b'\r\n', b'\n')
    assert hashlib.sha256(payload).hexdigest() == meta['sha256']
    header = ' '.join(meta['headers'])
    assert all(word in header for word in ('Earth (399)', 'ICRF', 'KM-S', 'DE441',
                                          {'moon': 'Moon (301)', 'sun': 'Sun (10)'}[body]))
    rows = csv.reader(io.StringIO(payload.decode('ascii')))
    assert next(rows) == 'jd_tdb x_km y_km z_km vx_km_s vy_km_s vz_km_s'.split()
    jd = 2451544.5 + (date(year, 1, 1) - date(2000, 1, 1)).days
    data = []
    for i, row in enumerate(rows):
        assert float(row[0]) == jd + i / 4
        data.append((tuple(map(float, row[1:4])), tuple(map(float, row[4:7]))))
    assert len(data) == meta['epochs'] == 1 + 4 * (date(year+1, 1, 1)-date(year, 1, 1)).days
    return data


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y*w-z*v, z*u-x*w, x*v-y*u


def diff(a, b):
    return tuple(x-y for x, y in zip(a, b))


def geometry(m, s):
    """Coefficients of mu_s in dh_m/dt and mu_m in dh_s/dt."""
    d = hypot(*diff(s, m))
    u = cross(m, s)
    return (tuple(x*(d**-3 - hypot(*s)**-3) for x in u),
            tuple(x*(hypot(*m)**-3 - d**-3) for x in u))


def daily_changes(year, length_scale=1.0):
    moon = states(year, 'moon')
    sun = states(year, 'sun')
    if length_scale != 1:
        def scaled(series):
            return [tuple(tuple(x*length_scale for x in vec) for vec in pair) for pair in series]
        moon, sun = scaled(moon), scaled(sun)
    basis = [geometry(x[0], y[0]) for x, y in zip(moon, sun)]
    # Boole's rule on each full day, using five 6-hour positions including both ends.
    weights = (7, 32, 12, 32, 7)
    out = {}
    for j, (source, track) in enumerate([('sun', moon), ('moon', sun)]):
        rows = []
        for i in range(0, len(track)-1, 4):
            delta = diff(cross(*track[i+4]), cross(*track[i]))
            integral = tuple(DAY/90 * fsum(w*basis[i+k][j][a] for k, w in enumerate(weights))
                             for a in range(3))
            rows.extend(zip(integral, delta))
        out[source] = rows
    return out


def fit(series):
    out = {}
    for body, rows in series.items():
        out[body] = fsum(x*y for x, y in rows) / fsum(x*x for x, y in rows)
        assert out[body] > 0
    out['factor'] = out['moon'] / out['sun']
    return out


def residuals(series, model):
    return {body: sqrt(fsum((y - x*model[body])**2 for x, y in rows) /
                       fsum(y*y for x, y in rows)) for body, rows in series.items()}


def calibration():
    training = daily_changes(2016)
    check = daily_changes(2025)
    frozen, other = fit(training), fit(check)
    # Change the common length unit. Only dimensional outputs should change.
    doubled = fit(daily_changes(2016, 2))
    for key, power in [('factor', 0), ('moon', 3), ('sun', 3)]:
        assert abs(doubled[key] / frozen[key] - 2**power) < 1e-10
    return dict(fit_2016=frozen, fit_2025_diagnostic_only=other,
                length_doubled_2016=doubled,
                fractional_rms_2016=residuals(training, frozen),
                fractional_rms_2025_frozen=residuals(check, frozen))


if __name__ == '__main__':
    print(json.dumps(calibration(), indent=2, allow_nan=False))
