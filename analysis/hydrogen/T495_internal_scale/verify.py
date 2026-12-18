"""Independent numerical cross-check. Requires SciPy 1.10+. Run after check.py and crossings.py."""
from math import exp, lgamma, log
from scipy.integrate import quad
from scipy.special import eval_genlaguerre
from check import read, key
from crossings import cdf


def prob(n, l, r):
    t = 2*r/n
    value = abs(eval_genlaguerre(n-l-1, 2*l+1, t))
    if t==0 or value==0:
        return 0.
    log_weight = 3*log(2/n) + lgamma(n-l) - log(2*n) - lgamma(n+l+1)
    return exp(2*log(r)+log_weight-t+2*l*log(t)+2*log(value))


def integrate(n,l,power,upper=None):
    # A finite upper limit 10 n² is ample for the high states, but
    # take at least 60 a0 to include the low-state tails.
    top = max(60,10*n*n) if upper is None else upper
    return quad(lambda r: prob(n,l,r)*r**power, 0, top, limit=500,
                epsabs=2e-14, epsrel=1e-11)[0]


def verify():
    err = []
    for s in read("states.csv"):
        n, l = int(s["n"]), int(s["ell"])
        for k,target in [(0,1),(1,float(s["mean_a0"])),(-1,1/float(s["harmonic_a0"]))]:
            err.append(abs(integrate(n,l,k)/target-1))
    assert len(err)==246 and max(err)<1e-9
    print("Normalization and two moments",len(err),"max relative error",max(err))
    for row in read("radial_shape.csv"):
        n,l = key(row["orbital"])
        for q in (10,50,90):
            assert abs(integrate(n,l,0,float(row[f"r{q}_a0"]))-q/100)<1e-12
    for row in read("node_examples.csv"):
        r = int(row["radius_a0"])
        for name in row["equal_states"].split():
            n,l = key(name)
            assert abs(integrate(n,l,0,r)-float(row["enclosed_probability"]))<1e-11
    pairs = read("crossings.csv")
    assert sum(int(row["adjacent"]) for row in pairs)==66
    assert len(pairs)==286 and all(p["adjacent"]==p["product_identity"] for p in pairs)
    # Non-node examples distinguish the two CDFs on either side.
    assert cdf(2,0,1)>cdf(2,1,1) and cdf(2,0,3)<cdf(2,1,3)
    assert int(sum(int(r["expands"]) for r in read("shell_pairs.csv")))==514
    lines=read("frequency_check.csv")
    assert len(lines)==7
    for row in lines:
        for k in ("mean","harmonic"):
            assert abs(float(row[k+"_delta_kHz"]))>float(row["u_kHz"])
    print("Quantiles, nodes, pair counts and frequency mismatches verified.")


if __name__ == "__main__":
    verify()
