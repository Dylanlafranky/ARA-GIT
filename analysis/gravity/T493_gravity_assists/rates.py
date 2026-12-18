"""T493C. Exploratory test of two angular rates along the same ephemerides."""
import numpy as np
from numpy.linalg import norm

from flyby import CASES, MU, load, write


def angular(a, b):
    return np.arctan2(norm(np.cross(a,b),axis=1),np.sum(a*b,axis=1))/20


def check(mission):
    _, _, p, u, _ = load(mission)
    radius = norm(p,axis=1)
    start = np.flatnonzero(radius <= 100000)[0]
    ix = np.flatnonzero(radius<=radius[start])
    assert ix[0]>0 and ix[-1]+1<len(p)
    w_pos = angular(p[ix-1],p[ix+1])
    w_heading = angular(u[ix-1],u[ix+1])
    s = radius[ix]
    sine_sq = (norm(np.cross(p[ix],u[ix]),axis=1)/(s*norm(u[ix],axis=1)))**2
    raw = w_pos*w_heading
    corr = raw/sine_sq
    theory = MU/s**3
    examples = []
    for label, k in (("outer",0), ("inner",np.flatnonzero(s<50000)[0]), ("closest",s.argmin())):
        examples.append(dict(mission=mission, where=label, r_km=s[k],
                             radius_turn_rad_s=w_pos[k], heading_turn_rad_s=w_heading[k],
                             sine_squared=sine_sq[k], raw_product=raw[k],
                             corrected_per_sec2=corr[k], reference_per_sec2=theory[k],
                             raw_pct_of_reference=100*raw[k]/theory[k],
                             corrected_err_pct=100*(corr[k]/theory[k]-1)))
    error = np.abs(corr/theory-1)*100
    summary = dict(mission=mission, n=len(s), median_abs_pct=np.median(error),
                    p95_abs_pct=np.quantile(error,.95), max_abs_pct=np.max(error),
                    min_sine_squared=sine_sq.min())
    return examples,summary


if __name__ == "__main__":
    rows,summaries = [],[]
    for name in CASES:
        examples,summary = check(name)
        rows.extend(examples)
        summaries.append(summary)
        print(summary)
    write("angular_rates.csv",rows)
    write("angular_check.csv",summaries)

