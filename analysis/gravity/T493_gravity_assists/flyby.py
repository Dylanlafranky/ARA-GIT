"""T493. Predict an equal-radius return using three inbound positions, then score it."""
import csv
from datetime import datetime, timedelta
import gzip
import hashlib
import json

import numpy as np
from numpy.linalg import norm
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq

from fetch import CASES, DATA, HERE

MU = 398600.435507                # JPL DE440, km^3/s^2
SUN = 1.32712440041279419e11     # km^3/s^2
EARTH_MASS = 5.97217e24          # kg


def unit(x):
    return x / norm(x)


def angle(x, y):
    return np.degrees(np.arctan2(norm(np.cross(x, y)), x @ y))


def table(name):
    meta = json.loads((DATA / (name+".json")).read_text(encoding="utf8"))
    payload = gzip.decompress((DATA / (name+".json.gz")).read_bytes())
    assert hashlib.sha256(payload).hexdigest() == meta["sha256"]
    block = json.loads(payload)["result"].split("$$SOE")[1].split("$$EOE")[0]
    rows = list(csv.reader(block.strip().splitlines(), skipinitialspace=True))
    x = np.asarray([row[2:8] for row in rows], dtype=float)
    assert x.shape == (meta["rows"], 6) and np.isfinite(x).all()
    t = np.arange(len(x))*meta["step_seconds"]
    return datetime.fromisoformat(meta["start_tdb"]), t, x[:, :3], x[:, 3:]


def load(mission):
    t0, t, p, v = table(mission)
    earth0, te, pe, ve = table(mission+"_Earth")
    assert earth0 == t0 and t[-1] == te[-1] and np.all(np.diff(t) == 10)
    return t0, t, p, v, CubicHermiteSpline(te, pe, ve, extrapolate=False)


def incoming(before, centre, after, step):
    """Only estimator inputs. The origin is Earth's centre. Units are km and seconds."""
    vel = (after-before)/(2*step)
    acc = ((after-centre) + (before-centre))/step**2
    radius = norm(centre)
    g = -acc @ unit(centre)
    assert g > 0 and centre @ vel < 0
    return vel, g*radius**2, angle(-centre, acc)


def two_body(r, vel, mu):
    """The radial axis at periapsis bisects the two equal-range positions."""
    h = np.cross(r, vel)
    ecc = np.cross(vel, h)/mu - unit(r)
    e = norm(ecc)
    assert e > 1
    phat = unit(ecc)
    rp = h @ h / (mu*(1+e))
    out = vel - 2*(vel @ phat)*phat
    pos = 2*(r @ phat)*phat - r
    assert np.isclose(norm(vel), norm(out)) and pos @ out > 0
    return out, pos, rp, phat, e


def closest(p, v, t, t0, j):
    """Three neighbouring positions give a circle in their own plane."""
    before, pivot, after = p[j-1:j+2]
    a, b = before-pivot, after-pivot
    rho = norm(a)*norm(b)*norm(a-b)/(2*norm(np.cross(a, b)))
    r = norm(pivot)
    speed = norm(v[j])
    from_gravity = np.sqrt(MU*rho)/r
    g = speed**2/rho
    return dict(near_epoch_tdb=str(t0+timedelta(seconds=int(t[j]))),
                near_km=r, local_circle_km=rho, near_speed=speed,
                inferred_speed=from_gravity, speed_err_pct=100*(from_gravity/speed-1),
                near_radial_speed=v[j] @ unit(pivot), near_g_m_s2=1000*g,
                near_C_s2=g/r, near_mu=g*r*r, near_mu_err_pct=100*(g*r*r/MU-1),
                rho_over_r=rho/r, escape_fraction_sq=2*r/rho,
                turn_infinite_from_curve_deg=np.degrees(2*np.arcsin(r/(rho-r))))


def solar_energy(pos, vel):
    return .5*(vel @ vel) - SUN/norm(pos)


def score(mission, track, boundary, step):
    t0, t, p, v, earth = track
    # Pick the first inward sample. The forecast needs only the three samples below.
    i = next(i for i, r in enumerate(p) if norm(r) <= boundary)
    k = step//10
    assert step == k*10 and i>k
    r, time = p[i], t[i]
    v_est, mu_est, misalign = incoming(p[i-k], r, p[i+k], step)
    pred, pred_r, pred_rp, axis, ecc = two_body(r, v_est, mu_est)
    fixed, _, _, _, _ = two_body(r, v_est, MU)
    V = earth(time, 1)
    delta = pred-v_est
    predicted_energy = V @ delta
    psi = angle(V, delta)
    chord = norm(delta)/norm(v_est)
    # Only now look up the held-out trajectory, speed columns and later Earth states.
    radii = norm(p, axis=1)
    j = np.argmin(radii)
    assert i+k < j and radii[i-1] > boundary
    end = j + np.flatnonzero(radii[j:] >= radii[i])[0]
    orbit = CubicHermiteSpline(t, p, v, extrapolate=False)
    finish = brentq(lambda s: norm(orbit(s))-norm(r), t[end-1], t[end])
    r2, v2 = orbit(finish), orbit(finish, 1)
    v1 = v[i]
    assert v2 @ r2 > 0 and abs(norm(r2)-norm(r)) < 1e-6
    R1, V2, R2 = earth(time), earth(finish, 1), earth(finish)
    energy = solar_energy(R2+r2,V2+v2)-solar_energy(R1+r,V+v1)
    coast = norm(V2+v2)-norm(V+v1)
    ideal_speed = norm(V+pred)-norm(V+v_est)
    local_energy = .5*(v2 @ v2-v1 @ v1)
    # Finite-radius impulse, not an asymptotic mission delta-v or measured planetary recoil.
    recoil = -(1000/EARTH_MASS)*delta*1000   # m/s per tonne
    ref_turn = angle(v1, v2)
    uinf = np.sqrt(v_est @ v_est - 2*mu_est/norm(r))
    vhat = unit(np.cross(np.cross(r,v_est),axis))
    u_in = uinf*(axis/ecc + np.sqrt(1-ecc**-2)*vhat)
    u_out = uinf*(-axis/ecc + np.sqrt(1-ecc**-2)*vhat)
    return dict(mission=mission, boundary_km=boundary, spacing_s=step, radius_km=norm(r),
                incoming_tdb=str(t0+timedelta(seconds=int(time))),
                outgoing_tdb=str(t0+timedelta(seconds=float(finish))),
                third_point_to_closest_min=(t[j]-time-step)/60,
                mu_from_three=mu_est, mu_err_pct=100*(mu_est/MU-1),
                inward_misalignment_deg=misalign, estimated_in_km_s=norm(v_est),
                earth_frame_in_km_s=norm(v1), earth_frame_out_km_s=norm(v2),
                predicted_rp_km=pred_rp, predicted_bend_deg=angle(v_est,pred), actual_bend_deg=ref_turn,
                direction_error_deg=angle(pred,v2), fixed_GM_error_deg=angle(fixed,v2),
                straight_error_deg=angle(v_est,v2), predicted_endpoint_error_km=norm(pred_r-r2),
                predicted_chord=chord, actual_chord=norm(unit(v2)-unit(v1)),
                predicted_change_km_s=norm(delta), measured_change_km_s=norm(v2-v1),
                alignment_deg=psi, signed_projection=np.cos(np.radians(psi)), earth_speed_km_s=norm(V),
                sun_frame_in_km_s=norm(V+v1), sun_frame_out_km_s=norm(V2+v2),
                speed_change_solar_km_s=coast, frozen_speed_change_km_s=ideal_speed,
                earth_frame_energy_difference_MJ_kg=local_energy,
                predicted_MJ_kg=predicted_energy, solar_MJ_kg=energy,
                energy_err_pct=100*(predicted_energy/energy-1),
                fixed_GM_MJ_kg=V @ (fixed-v_est), earth_GJ_per_tonne=-predicted_energy,
                momentum_Ns_per_tonne=norm(delta)*1e6, recoil_m_s_per_tonne=norm(recoil),
                orbit_parallel_m_s_per_tonne=unit(V) @ recoil,
                v_infinity_km_s=uinf, turn_infinite_deg=angle(u_in,u_out),
                speed_change_infinite_km_s=norm(V+u_out)-norm(V+u_in),
                **closest(p, v, t, t0, j))


def write(filename, rows):
    with (HERE / filename).open("w", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def analyse():
    rows = []
    for mission in CASES:
        track = load(mission)
        for boundary in (100000, 50000):
            for step in (60, 30, 120):
                rows.append(score(mission, track, boundary, step))
    return rows


if __name__ == "__main__":
    results = analyse()
    write("scores.csv", results)
    for result in results[::6]:
        print(result["mission"])
        for key, value in result.items():
            print(key, value)

