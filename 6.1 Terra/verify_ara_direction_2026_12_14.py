"""Read-only reconstruction of the existing T365 event and replication summaries.

Uses NumPy, the binned laboratory signals, the existing replication extracts
and the archived scales. Also checks selected T366/367 summary counts.
No data downloads, parameter changes, forecasts of new events or file writes.
"""
from collections import defaultdict
import csv
from pathlib import Path
import numpy as np


SOURCE = Path(__file__).resolve().parents[1] / "analysis/irrationality_path_calibration"
RUNGS = [("r-2_grandchild", 3, 13), ("r-1_child", 5, 25),
         ("r0_current", 10, 50), ("r1_parent", 20, 100), ("r2_grandparent", 40, 200)]


def rows(pattern):
    path, = SOURCE.glob(pattern)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def column(records, key):
    return np.array([float(r[key] or "nan") for r in records])


def check(a, b):
    np.testing.assert_allclose(a, b, rtol=1e-8, atol=1e-9, equal_nan=True)


def trailing(values, width):
    sums = np.r_[0., np.cumsum(values)]
    right = np.arange(1, len(sums))
    return sums[right] - sums[np.maximum(0, right-width)]


def ladder(stress, scales=None):
    data = []
    for index, (name, width, history) in enumerate(RUNGS):
        smoothed = trailing(stress, width) / np.minimum(width, np.arange(1, len(stress)+1))
        low, high = (scales[index-2] if scales is not None else
                     np.quantile(smoothed[:int(.8*len(stress))], [.05, .95]))
        uncapped = 2*(smoothed-low)/(high-low)
        xs = np.clip(uncapped, 0., 2.)
        delta = np.diff(smoothed, prepend=smoothed[0])
        up = trailing(np.maximum(delta, 0.), history)
        down = trailing(np.maximum(-delta, 0.), history)
        total = up+down
        xf = np.divide(2*down, total, out=np.ones_like(total), where=total>1e-15)
        u, v = 2*(xs-1), 2*(xf-1)
        h = np.divide(2*v, u+v, out=np.full_like(xs, np.nan),
                      where=(u>=0)&(v>=0)&(u+v>1e-15))
        gap = np.abs(xs-xf)
        closing = np.r_[np.zeros(width, bool), gap[width:]<gap[:-width]]
        data.append(dict(xS=xs, xF=xf, h=h, gap=gap, closing=closing,
                         uncapped=uncapped, smoothed=smoothed, total=total))
    return data


def crossings(h, value):
    return np.r_[False, (h[:-1]<value)&(h[1:]>=value)]


def alarms(data):
    gc, child, current = data[:3]
    return np.flatnonzero((gc["h"]>=.5)&crossings(child["h"], .5)
                          & ~(current["h"]>=1) & gc["closing"] & child["closing"])


def near(h, threshold, target, radius):
    indices = np.flatnonzero(crossings(h,threshold))
    local = indices[np.abs(indices-target)<=radius]
    if len(local):
        return local[np.argmin(abs(local-target))]


def dense():
    with np.load(SOURCE/"T362_SOURCE_EVENT101_QA_2MS.npz") as event:
        t, stress, disp = (event[k] for k in ("time","stress_mean","disp_mean"))
    data = ladder(stress)
    main = 1+np.argmax(np.diff(disp))
    saved = rows("T365_*DENSE_TIMESERIES.csv")
    for k, values in (("time_s",t), ("stress_mpa",stress), ("displacement_micrometre",disp)):
        check(values, column(saved,k))
    for (name,_,_), level in zip(RUNGS, data):
        for field in ("xS","xF","h","gap"):
            check(level[field], column(saved,name+"_"+field))
    indices = alarms(data)
    split=int(.8*len(stress))
    alarm, = indices[indices>=split]
    for (name,_,_),level in zip(RUNGS,data):
        print("All holdout crossings for",name,"at 0.5, 0.75 and 1.0",
              [int(crossings(level["h"],q)[split:].sum()) for q in (.5,.75,1.)])
    check([alarm], column(rows("T365_*DENSE_ALARM_BOUTS.csv"),"start_index"))
    for r in rows("T365_*DENSE_LANDMARKS.csv"):
        h = data[int(r["rung"])+2]["h"]
        j = near(h,float(r["landmark"]),main,250)
        check([j, 1000*(t[main]-t[j])], [int(r["cross_index"]),float(r["lead_ms"])])
    print(len(t),"bins. Alarm, displacement marker and gap in ms",alarm,main,1000*(t[main]-t[alarm]))
    print("alarm time, main time, displacement step in micrometres at each",
          t[alarm],t[main],disp[alarm]-disp[alarm-1],disp[main]-disp[main-1])
    print("level, history in ms, xS, xF, smoothed MPa change, total absolute MPa movement, before clipping")
    for (name,_,history), r in zip(RUNGS,data):
        change=r["smoothed"][alarm]-r["smoothed"][alarm-history]
        travel=r["total"][alarm]
        check(1-change/travel, r["xF"][alarm])
        print(name, history*2, *(round(float(x),7) for x in
              [r["xS"][alarm],r["xF"][alarm],change,travel,r["uncapped"][alarm]]))


def replication():
    scales = defaultdict(dict)
    for r in rows("T365_SOURCE_ACOSTA_TENSION_SCALE_LADDER.csv"):
        scales[r["medium"]][int(r["rung"])] = [float(r[k]) for k in
            ("smoothed_stress_q05_mpa","smoothed_stress_q95_mpa")]
    events=defaultdict(list)
    for r in rows("T363_SOURCE_ACOSTA_STRESS_EVENTS_15.csv"):
        events[r["medium"],r["event"]].append(r)
    saved=rows("T365_*REPLICATION_EVENTS.csv")
    recorded_bouts=rows("T365_*REPLICATION_ALARM_BOUTS.csv")
    found=[]
    for r in saved:
        m,e=r["medium"],r["event"]
        sample=sorted(events.pop((m,e)),key=lambda a:int(a["relative_row"]))
        index=column(sample,"relative_row").astype(int)
        marker,=np.flatnonzero(index==0)
        data=ladder(column(sample,"stress_mpa"), scales[m])
        for i, tag in enumerate(["grandchild_half","child_half","current_full","parent_full","grandparent_full"]):
            pos=near(data[i]["h"], .5 if i<2 else 1,marker,128)
            check(np.nan if pos is None else index[pos],float(r[tag+"_relative_row"] or "nan"))
        alarm=alarms(data)
        hits=[]
        for group in np.split(alarm, np.where(np.diff(alarm)>101)[0]+1):
            if len(group):
                found.append((m,e,int(index[group[0]]),int(index[group[-1]]),len(group)))
                if group[0]<=marker<=group[0]+101:
                    hits.append(index[group[0]])
        check(hits[0] if hits else np.nan,float(r["forecast_start_relative_row"] or "nan"))
    expected=[(r["medium"],r["event"],int(r["start_relative_row"]),int(r["end_alarm_relative_row"]),
               int(r["alarm_samples"])) for r in recorded_bouts]
    if events or found!=expected:
        raise ValueError("Replication trace or bout mismatch")
    print("replication bouts",found)
    for r in saved:
        gc,ch,cur=(float(r[k+"_relative_row"] or "nan") for k in
                   ("grandchild_half","child_half","current_full"))
        if (gc<=cur)!=(r["grandchild_no_later_than_current"]=="True") or (
            gc<=ch<=cur)!=(r["full_declared_order"]=="True"):
            raise ValueError("Order mismatch")
    older={(r["medium"],r["event"]):int(r["child_cross_relative_row"])
           for r in rows("T364_*REPLICATION_EVENTS.csv")}
    print("Fluid event 1 crossing in T364, then in T365 current rung",
          older["fluid","1"],next(r["current_full_relative_row"] for r in saved
                                  if r["medium"]=="fluid" and r["event"]=="1"))
    for medium in ("dry","fluid"):
        subset=[r for r in saved if r["medium"]==medium]
        print(medium,len(subset),"events, grandchild <= current / complete order / alarm",
              *(sum(r[k]=="True" for r in subset) for k in
              ("grandchild_no_later_than_current","full_declared_order","forecast_contains_drop")))


def acoustic():
    bouts=[r for r in rows("T366_*BOUTS.csv") if r["record"]=="Wgn23" and r["channel"]=="acoustic"]
    linked,=[r for r in bouts if r["contains_failure"]=="True"]
    earlier=sum(r["earlier_false"]=="True" for r in bouts)
    print("Wgn23 total, earlier, lead (s)",len(bouts),earlier,linked["lead_s"])
    check([len(bouts),earlier,float(linked["lead_s"])],[32,31,.5976])
    hold=[r for r in rows("T367_*EVENT_QA.csv") if r["role"]=="holdout"]
    active=[r for r in rows("T367_*FEATURE_WEIGHTS.csv") if r["active_weight"]=="True"]
    print("T367 holdout events by specimen",[(r["record"],r["events"]) for r in hold])
    check([sum(int(r["events"]) for r in hold),len(active)],[59,0])


if __name__=="__main__":
    dense()
    replication()
    acoustic()
