"""T491. Streaming event definitions and real-time availability of breath landmarks."""
from dataclasses import dataclass
import numpy as np

MARK = np.arange(1,21)/20
MAIN = [4,9,14,19]
MODES = ("same","opposite","line","median3")
TOLS = (.125,.25,.5)
LEAD = .25


@dataclass(frozen=True)
class Turn:
    first: int
    last: int
    confirmed: int
    value: float
    time: float


def trailing(raw, fs, width):
    n = round(width*fs)
    cs = np.cumsum(np.r_[0, raw],dtype=np.int64)
    y = np.zeros(len(raw))
    y[n-1:] = (cs[n:]-cs[:-n])/n
    y[:n-1] = cs[1:n]/np.arange(1,n)
    return y


def turns(y, fs, fraction):
    """A decision at i uses only values through i. Confirm a retreat from a high or low."""
    def threshold(i):
        a,b = np.percentile(y[i+1-30*fs:i+1],[10,90])
        return max((b-a)*fraction, 1e-9)
    first = last = 30*fs
    high = True
    extreme = y[first]
    eps = threshold(first)
    for i in range(first+1,len(y)):
        delta = y[i]-extreme if high else extreme-y[i]
        if delta > 0:
            first = last = i
            extreme = y[i]
        elif delta == 0:
            last = i
        elif -delta >= eps:
            yield Turn(first,last,i,extreme,(first+last)/(2*fs))
            high = not high
            first = last = i
            extreme = y[i]
            eps = threshold(i)


def arrival(y, fs, old, start):
    """First entrance through each mark. No endpoint estimate is passed to this function."""
    anchor = start.last
    frac = (y[anchor:]-start.value)/(old.value-start.value)
    n = len(frac)
    j = np.searchsorted(np.maximum.accumulate(frac),1-MARK/2)
    good = j<n
    t = np.full(len(MARK),np.nan)
    issued = np.full(len(MARK),np.nan)
    v = j[good]
    assert np.all(v>0)
    u = (1-MARK[good]/2-frac[v-1])/(frac[v]-frac[v-1])
    t[good] = (v-1+u+anchor)/fs
    issued[good] = np.maximum(start.confirmed,v+anchor)/fs
    return t,issued


def durations(hist):
    # For a coming rise, last is a fall. The three completed rises are alternate intervals.
    t = np.array([r.time for r in hist[-7:]])
    hs = np.diff(t)
    return hs[-2],hs[-1],np.median(hs[::2])


def predict(arrival_times,hist):
    same,other,typical = durations(hist)
    phase = np.arccos(1-MARK)/np.pi
    return dict(same=arrival_times+same*phase,opposite=arrival_times+other*phase,
                line=arrival_times+same*MARK/2,median3=arrival_times+typical*phase)


def pairs(y,fs,old,start,end,right,at):
    """Use a fixed ruler and the first return crossing after the turn."""
    if right is None:
        return np.nan
    x = (y[end.last:right.first+1]-start.value)/(old.value-start.value)
    both = []
    for key in (4,9):
        level = 1-MARK[key]/2
        if not (np.isfinite(at[key]) and at[key]<end.time and x[0]>level):
            return np.nan
        js = np.flatnonzero(x<=level)
        if not len(js):
            return np.nan
        j = js[0]
        back = (end.last+j-1+(x[j-1]-level)/(x[j-1]-x[j]))/fs
        both.append((back+at[key])/2)
    return np.mean(both)


def analyse(raw,fs,width=.20,fraction=.20):
    y = trailing(raw,fs,width)
    points = list(turns(y,fs,fraction))
    data = []
    for j in range(7,len(points)):
        r = points[j]
        old, start = points[j-2:j]
        if start.first < 60*fs:
            continue
        assert (r.value-start.value)*(old.value-start.value)>0
        # Stop at the first extreme to score all passages, with late crossings retained.
        at,issued = arrival(y[:r.first+1],fs,old,start)
        h = points[j-7:j]
        same,other,typical = durations(h)
        pred = predict(at,h)
        nxt = points[j+1] if j+1<len(points) else None
        mid = pairs(y,fs,old,start,r,nxt,at)
        dist = (r.value-start.value)/(old.value-start.value)
        assert np.all((dist+1e-12 >= 1-MARK/2) | np.isnan(at))
        assert np.all((dist-1e-12 <= 1-MARK/2) | np.isfinite(at))
        data.append(dict(idx=j,high=r.value>start.value,turn=r.time,first=r.first,confirm=r.confirmed,
                   prior_same=same,prior_opposite=other,span=dist,duration=r.time-start.time,
                   available=r.time-issued,cross=at,paired=mid-r.time,right=nxt is not None,
                   base_lead=r.time-start.confirmed/fs,repeat=start.time+same-r.time,
                   **{k:v-r.time for k,v in pred.items()}))
    assert data
    return {k:np.array([r[k] for r in data]) for k in data[0]},points,y


def check_prefix(data,points,y,fs):
    """At 3 spread-out eligible times per record, discard everything after issue."""
    num = 0
    for key in (4,9,14):
        options = np.flatnonzero(data["available"][:,key]>=LEAD)
        if not len(options):
            continue
        i = options[len(options)//2]
        j = data["idx"][i]
        stamp = data["turn"][i]-data["available"][i,key]
        k = round(stamp*fs)
        prefix = y[:k+1]
        history = list(turns(prefix,fs,.20))
        assert len(history)==j and history[-7:]==points[j-7:j]
        at,issued = arrival(prefix,fs,*history[-2:])
        assert abs(issued[key]-stamp)<1e-10
        for name,est in predict(at,history).items():
            assert abs(est[key]-(data["turn"][i]+data[name][i,key]))<1e-10
        num+=1
    return num

