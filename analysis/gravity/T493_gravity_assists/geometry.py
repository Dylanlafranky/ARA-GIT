"""Plane projections of the ephemeris sampled along the cumulative pull coordinate."""
import json

import numpy as np
from numpy.linalg import norm
from scipy.integrate import cumulative_trapezoid

from flyby import CASES, MU
from transfer import passage


def sample(mission):
    orbit, earth, first, near, last, _, ex, ey, _, centre, radius = passage(mission)
    t = np.unique(np.r_[np.arange(first,last,1.), near, last])
    r = orbit(t)
    strength = MU/norm(r,axis=1)**2
    pull = cumulative_trapezoid(strength,t,initial=0.)
    rate = -np.sum(r*earth(t,1),axis=1)*strength/norm(r,axis=1)
    work = cumulative_trapezoid(rate,t,initial=0.)
    tq = np.interp(np.arange(401)/400,pull/pull[-1],t)
    r, u = orbit(tq), orbit(tq,1)
    series = np.column_stack((r@ey, r@ex, u@ey, u@ex, (tq-near)/60, norm(r,axis=1),
                              norm(u,axis=1), np.interp(tq,t,work), np.interp(tq,t,rate)))
    return dict(mission=mission, radius=round(radius,6), offset=round(norm(centre),6),
                samples=[[round(float(x),d) for x,d in zip(row,[1,1,5,5,3,1,5,3,6])]
                         for row in series])


if __name__ == "__main__":
    print(json.dumps([sample(m) for m in CASES],separators=(",",":")))

