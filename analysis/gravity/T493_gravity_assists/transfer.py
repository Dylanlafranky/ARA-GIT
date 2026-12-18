"""T493B. Compare the predicted velocity circle with the 3-D data and integrate work."""
import numpy as np
from numpy.linalg import norm
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq

from flyby import CASES, MU, incoming, load, unit, write


def passage(mission):
    _, t, p, v, earth = load(mission)
    radius = norm(p, axis=1)
    i = np.flatnonzero(radius <= 100000)[0]
    u, strength, _ = incoming(p[i-6], p[i], p[i+6], 60)
    h = np.cross(p[i], u)
    nhat = unit(h)
    ecc = np.cross(u,h)/strength - unit(p[i])
    phat, qhat = unit(ecc), np.cross(nhat, unit(ecc))
    R = strength/norm(h)
    centre = R*np.cross(nhat,ecc)
    orb = CubicHermiteSpline(t, p, v)
    j = radius.argmin()
    mid = brentq(lambda s: orb(s) @ orb(s,1), t[j-1], t[j+1])
    out = brentq(lambda s: norm(orb(s))-radius[i], mid, t[-1])
    start = t[i]
    eligible = (t>t[i+6]) & (t<=out)
    return orb, earth, start, mid, out, t[eligible], phat, qhat, nhat, centre, R


def velocity_circle(mission, obs):
    orb, _, start, mid, out, times, phat, qhat, nhat, centre, R = obs
    relative = orb(times, 1)-centre
    z = relative @ nhat
    in_plane = norm(relative-z[:, None]*nhat, axis=1)
    miss = np.hypot(in_plane-R,z)
    check = np.r_[start,times,out]
    w = orb(check, 1)-centre
    angles = np.unwrap(np.arctan2(w @ qhat, w @ phat))
    sweep = np.degrees(angles[-1]-angles[0])
    r = orb(check)
    orbital = np.unwrap(np.arctan2(r @ qhat, r @ phat))
    return dict(mission=mission, n_velocity=len(times), circle_radius_km_s=R,
                centre_offset_km_s=norm(centre), median_miss_m_s=1000*np.median(miss),
                max_miss_m_s=1000*max(miss), median_pct=100*np.median(miss)/R,
                max_pct=100*max(miss)/R, arc_deg=sweep,
                radial_sweep_deg=np.degrees(orbital[-1]-orbital[0]),
                centre_x=centre[0], centre_y=centre[1], centre_z=centre[2])


def integrate(mission, obs, dt):
    orb, earth, start, mid, out, _, _, _, _, _, R = obs
    rp = norm(orb(mid))
    enter, leave = [brentq(lambda s: norm(orb(s))-2*rp,a,b)
                    for a,b in ((start,mid),(mid,out))]
    times = np.unique(np.r_[np.arange(start,out,dt),enter,mid,leave,out])
    r, u, V = orb(times), orb(times,1), earth(times,1)
    radius = norm(r, axis=1)
    a = -MU*r/radius[:,None]**3
    rate = np.sum(a*V, axis=1)
    local = np.sum(a*u, axis=1)
    def total(x):
        return np.trapezoid(x, times, axis=0)
    pull = cumulative_trapezoid(norm(a, axis=1), times, initial=0.)
    work = cumulative_trapezoid(rate, times, initial=0.)
    local_work = cumulative_trapezoid(local, times, initial=0.)
    delta = total(a)
    i, j, k = np.searchsorted(times,[enter,mid,leave])
    half_t = np.interp(pull[-1]*.5, pull, times)
    zero = np.flatnonzero(rate[1:]*rate[:-1] < 0)
    if len(zero):
        s = zero[0]
        flip = brentq(lambda t: earth(t,1) @ orb(t), times[s], times[s+1])
        flip_x = 2*np.interp(flip, times, pull)/pull[-1]
    return dict(mission=mission, quadrature_s=dt, duration_hours=(out-start)/3600,
                peri_km=rp, total_scalar_pull_km_s=pull[-1], net_impulse_km_s=norm(delta),
                impulse_vector_error_m_s=1000*norm(delta-(u[-1]-u[0])),
                inside_2rp_time_pct=100*(leave-enter)/(out-start),
                inside_2rp_pull_pct=100*(pull[k]-pull[i])/pull[-1],
                cumulative_x_at_peri=2*pull[j]/pull[-1], half_pull_minus_peri_s=half_t-mid,
                local_in_MJ_kg=local_work[j], local_out_MJ_kg=local_work[-1]-local_work[j],
                local_net_MJ_kg=local_work[-1], solar_exchange_in_MJ_kg=work[j],
                solar_exchange_out_MJ_kg=work[-1]-work[j], solar_exchange_MJ_kg=work[-1],
                positive_exchange_MJ_kg=total(np.maximum(rate,0)),
                negative_exchange_MJ_kg=total(np.minimum(rate,0)),
                sign_changes=len(zero), first_change_from_peri_min=(flip-mid)/60 if len(zero) else "",
                x_at_first_sign_change=flip_x if len(zero) else "",
                inside_2rp_MJ_kg=work[k]-work[i], expected_local_in=MU*(1/rp-1/radius[0]))


def analyse():
    circles, transfers = [], []
    for mission in CASES:
        obs = passage(mission)
        circles.append(velocity_circle(mission, obs))
        transfers.extend(integrate(mission, obs, h) for h in (1., 2.))
    return circles, transfers


if __name__ == "__main__":
    circles, transfers = analyse()
    write("circles.csv", circles)
    write("transfer.csv", transfers)
    for row in circles + transfers[::2]:
        for k,v in row.items():
            print(k,v)

