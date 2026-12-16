"""Historical arithmetic audit of TheFormula folders 19 and 20 only.

Python 3.10+, NumPy and SciPy. No use of a later ENSO outcome, no file
writes. The June scripts are not imported. Paired rows keep the same
forecast origins. This script neither selects nor tunes a new forecaster.
"""
from pathlib import Path
import csv
import json
import math

import numpy as np
from scipy.signal import butter, find_peaks, sosfilt

BASE = Path(__file__).resolve().parents[1] / "TheFormula"
F19 = next(BASE.glob("19 -*"))
DATA = BASE / "Claude4.8"
TAU = 2*np.pi
GOLDEN = (1+math.sqrt(5))/2
MONTHS = (3,6,12,24)


def load():
    with (DATA/"nino34_long_anom.csv").open(encoding="utf-8-sig") as src:
        nino = {d[:7]:float(x) for d,x in list(csv.reader(src))[1:] if float(x)>-90}
    def wwv(zone):
        lines = (DATA/f"wwv_{zone}.dat").read_text().splitlines()
        return {row[0][:4]+"-"+row[0][4:]:float(row[2]) for row in map(str.split,lines)
                if len(row)==3 and len(row[0])==6 and row[0].isdigit()}
    east,west = wwv("east"),wwv("west")
    with (DATA/"SN_m_tot.csv").open() as src:
        solar = {f"{int(v[0]):04d}-{int(v[1]):02d}":float(v[3])
                 for v in csv.reader(src,delimiter=';') if len(v)>=4 and float(v[3])>=0}
    dates = sorted(nino.keys() & east.keys() & west.keys())
    for keys in [dates,sorted(nino),sorted(solar)]:
        assert list(np.arange(np.datetime64(keys[0],"M"),np.datetime64(keys[-1],"M")+1).astype(str)) == keys
    assert (len(nino),len(solar),len(dates),dates[-1]) == (1872,3328,552,"2025-12")
    return (nino,solar,dates,np.array([nino[k] for k in dates]),
            np.array([east[k]+west[k] for k in dates]))


def cc(x,y):
    return float(np.corrcoef(x,y)[0,1])


def delta(x):
    return np.diff(x,prepend=x[0])


def norm(x,tr):
    return (x-x[:tr].mean())/x[:tr].std()


def wall(v,tr):
    x = v[:tr]
    slope = delta(x)
    scale = x.std()/(slope.std()+1e-9)
    phase = np.arctan2(slope*scale,x)
    radius = np.sqrt(x*x+(slope*scale)**2)
    sectors = ((phase+np.pi)/TAU*24).astype(int)%24

    def medians(z):
        ids = sectors[:len(z)]
        m = np.array([np.median(z[ids == b]) if (ids==b).sum()>=3 else np.nan for b in range(24)])
        keep = np.isfinite(m)
        if keep.sum()<2:
            return np.full(24, np.nanmedian(m) if keep.any() else 0.)
        return np.interp(np.arange(24),np.where(keep)[0],m[keep],period=24)

    return scale,medians(np.diff(np.unwrap(phase))),medians(radius)


def advance(x,s,terrain):
    scale,turn,radii = terrain
    theta = np.arctan2(s*scale,x)
    sector = ((theta + np.pi)/TAU*24).astype(int)%24
    t = theta+turn[sector]
    return radii[sector]*np.cos(t),radii[sector]*np.sin(t)/scale


def ar_roll(x,tr,origins,h):
    def rows(i):
        return np.column_stack([np.ones(len(i))]+[x[i-j] for j in range(6)])
    o = np.arange(5,tr-1)
    coeff = np.linalg.lstsq(rows(o),x[o+1],rcond=None)[0]
    hist = [x[origins-j] for j in range(6)]
    for _ in range(h):
        y = coeff[0]+sum(coeff[1+j]*v for j,v in enumerate(hist))
        hist = [y]+hist[:-1]
    return hist[0]


def check(values, saved):
    for key,value in values.items():
        if round(value,4) != saved[key]:
            raise ValueError(f"{key} replays as {value:.7f}, archive {saved[key]}")


def nested(dates,nino,wwv):
    saved = json.loads((F19/"frozen_sphere_nested_NINO_WWV_result.json").read_text())
    n = len(dates)
    tr = round(n/GOLDEN)
    x,w = norm(nino,tr),norm(wwv,tr)
    tx,tw = wall(x,tr),wall(w,tr)
    corr = [cc(w[:tr-j],x[j:tr]) for j in range(19)]
    lag = int(np.argmax(abs(np.array(corr))))
    beta = abs(corr[lag])
    gain,intercept = np.polyfit(w[:tr-lag],x[lag:tr],1)
    assert lag == saved["lead"] == 6
    np.testing.assert_allclose([gain,beta],[saved["g"],saved["beta"]],rtol=1e-11)
    print("19 paired",dates[0],dates[tr-1],dates[tr],dates[-1],"lag",lag,"beta",beta)

    def roll(t,h,mode):
        u,s = x[t],delta(x)[t]
        v,q = w[t],delta(w)[t]
        # lagged array begins at t-6. The first use of a future reading
        # occurs at i=7 (forecast step eight).
        history = [w[t+j] for j in range(-lag,1)]
        for i in range(h):
            u,s = advance(u,s,tx)
            if mode != "pure":
                u = u+beta*(gain*history[i]+intercept-u)
            if mode == "blind":
                v,q = advance(v,q,tw)
                history.append(v)
            elif mode == "fed" and i+1+lag<h:
                history.append(w[t+i+1])
        return u

    for h in MONTHS:
        t = np.arange(tr,n-h)
        y = x[t+h]
        predictions = {m:roll(t,h,m) for m in ("pure","blind","fed")}
        predictions.update(ar=ar_roll(x,tr,t,h),pers=x[t])
        scores = {k:cc(v,y) for k,v in predictions.items()}
        check(scores,saved[str(h)])
        assert len(t)==saved[str(h)]["n"]
        def features(idx):
            return np.column_stack([np.ones(len(idx)),x[idx],w[idx],w[idx-6]])
        def linear(stop):
            idx = np.arange(6,stop)
            weights = np.linalg.lstsq(features(idx),x[idx+h],rcond=None)[0]
            return cc(features(t)@weights,y)
        old,strict = linear(tr),linear(tr-h)
        print(h,len(t),*(f"{k} {v:+.6f}" for k,v in scores.items()),
              f"LR archived {old:+.6f}  LR training labels only {strict:+.6f}",
              "first target",dates[tr+h],"latest driver used",dates[tr+h-1-lag],
              "last LR training label",dates[tr+h-1],"corrected",dates[tr-1])


def self_contained(v):
    saved = json.loads((F19/"frozen_sphere_fractal_selfcontained_result.json").read_text())
    n = len(v)
    tr = round(n/GOLDEN)
    x = norm(v,tr)
    cur = x.copy()
    idx = np.arange(n)+1
    bands = []
    for width in (6,12,24,48):
        sums = np.r_[0.,cur.cumsum()]
        start = np.maximum(0,idx-width)
        smooth = (sums[idx]-sums[start])/(idx-start)
        bands.append(cur-smooth)
        cur = smooth
    bands.append(cur)
    np.testing.assert_allclose(sum(bands),x,atol=1e-12)
    sl = [delta(a) for a in bands]
    terrain = [wall(a,tr) for a in bands]
    coupling = [cc(a[:tr],b[:tr]) for a,b in zip(sl,sl[1:])]
    print("19 internal",n,tr,"adjacent slope correlations",np.round(coupling,5))
    for h in MONTHS:
        t = np.arange(tr,n-h)
        def roll(linked):
            initial = [(a[t],s[t]) for a,s in zip(bands,sl)]
            for _ in range(h):
                step = []
                for j,(a,s) in enumerate(initial):
                    value,slope = advance(a,s,terrain[j])
                    if j and linked:
                        value += .10*coupling[j-1]*initial[j-1][1]*terrain[j-1][0]
                    step.append((value,slope))
                initial = step
            return sum(a for a,_ in initial)
        scores = dict(coup=cc(roll(True),x[t+h]),nocoup=cc(roll(False),x[t+h]),
                      ar=cc(ar_roll(x,tr,t,h),x[t+h]),pers=cc(x[t],x[t+h]))
        print(h,*(f"{k} {v:+.6f}" for k,v in scores.items()))
        check(scores,saved[str(h)])
        assert len(t)==saved[str(h)]["n"]


# June folder 20. Periods, filtering, clipping and anchor positions are held fixed.
def measure(past,period):
    if 4*period>len(past):
        return None
    filt = butter(2,[1.2/period,2.8/period],btype="bandpass",output="sos")
    bp = sosfilt(filt,past-past.mean())
    amp = np.ptp(bp[-period:])/2
    if amp<1e-9 or len(bp)<2*period+5:
        return None
    ratio = bp[-1]/amp
    z = np.clip(ratio,-.99,.99)
    rising = bp[-1]>bp[-2]
    theta = np.arccos(z)*(-1 if rising else 1)
    w = bp[-3*period:]
    pk = find_peaks(w,distance=period//2)[0]
    tr = find_peaks(-w,distance=period//2)[0]
    f = .5
    if len(tr)>=2:
        high = pk[(pk>tr[-2])&(pk<tr[-1])]
        if len(high):
            f = np.clip((high[-1]-tr[-2])/(tr[-1]-tr[-2]),.15,.85)
    return period,amp,theta,f,ratio


def read_loops(past,exponents):
    return [v for e in exponents if (v:=measure(past,2**e)) is not None]


def shaped(t,f):
    u = np.asarray(t)/TAU % 1
    return np.where(u < 1-f, np.cos(np.pi*u/(1-f)), -np.cos(np.pi*(u-(1-f))/f))


def predict(past,loops,h,keys):
    # Use the historical starting angle for the variants the original compared.
    out = {key:past.mean() for key in keys}
    for period,amp,theta,f,_ in loops:
        t = theta + TAU*np.asarray(h)/period
        y = shaped(t,f)
        ar = min((1-f)/f,3.)
        out["cosine"] += amp*np.cos(t)
        if "shaped" in out:
            out["shaped"] += amp*y
        if "size_shape" in out:
            out["size_shape"] += amp*ar*y
            out["size_only"] += ar*y
    return out


def circle_check(data,solar=False):
    name = "sunspots" if solar else "ENSO"
    dates = sorted(data)
    x = np.array([data[k] for k in dates])
    n = len(x)
    exps = range(2,10 if solar else 8)
    horizons = np.array([12,24,60,132] if solar else [3,6,12,18,24])
    idx = np.arange(n-700 if solar else n-500,n-max(horizons),4 if solar else 3)
    keys = ["persistence","cosine"] + ([] if solar else ["shaped"]) + ["size_shape","size_only"]
    predictions = {k:[] for k in keys}
    phase_gaps = []
    for t in idx:
        past = x[:t]
        loops = read_loops(past,exps)
        row = predict(past,loops,horizons,keys[1:])
        row["persistence"] = np.full(len(horizons),past[-1])
        for key in keys:
            predictions[key].append(row[key])
        for period,amp,theta,f,ratio in loops:
            z = np.cos(theta)
            mismatch = abs(float(shaped(theta,f))-z)
            # Pure zero-step inverse, never fit or used for another forecast.
            frac = abs(theta)/np.pi
            u0 = 1-f*frac if theta < 0 else (1-f)*frac
            assert abs(shaped(TAU*u0,f)-z)<1e-11
            phase_gaps.append((f!=.5,abs(ratio)>.99,mismatch))
    print("20 rolling",name,len(idx),"first origin",dates[idx[0]-1],keys)
    phases = np.array(phase_gaps)
    print("rung observations",len(phases),"asymmetric",int(phases[:,0].sum()),
          "input clipped",int(phases[:,1].sum()),"zero-step shifts >1e-10",
          int(sum(phases[:,2]>1e-10)),"median abs shift on asymmetric inputs",
          np.median(phases[phases[:,0]>0,2]))
    for j,h in enumerate(horizons):
        estimates = [np.array(predictions[k])[:,j] for k in keys]
        def scores(target):
            return " ".join(f"{cc(y,x[target]):+.6f}" for y in estimates)
        print(h,"archived",scores(idx+h),"same predictions aligned",scores(idx+h-1))

    # Different script, a single frozen origin. Its h=1 already pairs with
    # the first unseen value. Only the two published variants are evaluated.
    end = int(.63*n)
    past = x[:end]
    loops = read_loops(past,exps)
    h = np.arange(1,n-end+1)
    frozen = predict(past,loops,h,["shaped","cosine"])
    p = math.lcm(*(r[0] for r in loops))
    truth = x[end:]
    m = len(h)//3
    for key in ("shaped","cosine"):
        y = frozen[key]
        assert np.max(abs(y[p:]-y[:-p])) < 1e-8
        print("20 frozen",name,dates[end-1],len(truth),"repeat",p,key,
              "whole",round(cc(y,truth),6),"near",round(cc(y[:m],truth[:m]),6),
              "far",round(cc(y[2*m:],truth[2*m:]),6),
              "max repeat difference",np.max(abs(y[p:]-y[:-p])))


if __name__ == "__main__":
    nino,solar,dates,n,w = load()
    nested(dates,n,w)
    self_contained(np.array([nino[k] for k in sorted(nino)]))
    circle_check(nino)
    circle_check(solar,solar=True)
