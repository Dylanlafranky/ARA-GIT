"""T490. One-dimensional camera motion, previous ruler, repeated and incoming marks."""
import argparse
import csv
import hashlib
import json
import zipfile
from math import acos, pi, sqrt
from pathlib import Path
from statistics import mean, median

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE/"data"/"mass_spring_data.zip"
MARKS = (("q", .25), ("h", .50), ("s", .75))
AFTER = ("matched", "quarter", "half", "three_quarters", "equilibrium")
BEFORE = ("circle", "line", "quadratic", "repeat_half", "old_rate")
ANGLE = acos(1-.25)
FACTOR = ANGLE/(acos(1-.5)-ANGLE)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes():
    return {f.name: sha(f) for f in [HERE/"PLAN.md", HERE/"linear.py", SOURCE]}


def save(path, rows):
    with path.open("x", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def source(run):
    name = ("fig4_damped_record/record_fig4.txt" if run == 0 else
            f"table3_repetitions/measurement_{run:02}.txt")
    with zipfile.ZipFile(SOURCE) as z:
        lines = z.read("mass_spring_data/"+name).decode("utf8").splitlines()
    t, y = np.loadtxt(lines[2:], usecols=(0,1), unpack=True)
    assert np.all(np.isfinite(t+y)) and np.all(np.diff(t)>0)
    return t, y


def time_at(t, y, j, value):
    frac = (value-y[j-1])/(y[j]-y[j-1])
    assert 0 <= frac <= 1
    return t[j-1]+frac*(t[j]-t[j-1])


def excursions(t, y):
    # Zero samples stay with the preceding sign until the opposite sign appears.
    nz = np.flatnonzero(y)
    edges = nz[1:][y[nz[:-1]]*y[nz[1:]] < 0]
    for start, stop in zip(edges,edges[1:]):
        values = abs(y[start:stop])
        ties = start+np.flatnonzero(values==values.max())
        first, last = ties[0], ties[-1]
        target = (t[first]+t[last])/2
        alt = target
        if first==last:
            x = (t[first-1:first+2]-target)
            a,b,_ = np.polyfit(x, abs(y[first-1:first+2]),2)
            if a<0 and x[0] <= -b/(2*a) <= x[-1]:
                alt = target-b/(2*a)
        yield dict(start=int(start), stop=int(stop), turn=target, alt=alt, first=int(first),
                   last=int(last), value=y[first], left=time_at(t,y,start,0), right=time_at(t,y,stop,0))


def incoming(t, y, old, opposite, i):
    """Prediction uses two completed extrema and data through sample i only."""
    assert i>=opposite["stop"]
    a, b = old["value"], opposite["value"]
    half = opposite["turn"]-old["turn"]
    j = opposite["last"]
    d = 2*(a-y[j:i+1])/(a-b)
    hits = {}
    for key, mark in MARKS:
        ix = np.flatnonzero((d[:-1]>mark)&(d[1:]<=mark))
        if not len(ix):
            return None
        k = int(ix[0]+1)
        hits[key] = (j+k,time_at(t[j:i+1],d,k,mark))
    idx,q = hits["q"]
    h = hits["h"][1]
    assert q>h and idx<=i
    dt = q-h
    return dict(issued=max(idx,opposite["stop"]), q_in=q, h_in=h, s_in=hits["s"][1],
                circle=q+FACTOR*dt, line=q+dt, quadratic=q+dt/(sqrt(2)-1),
                repeat_half=opposite["turn"]+half, old_rate=q+half*ANGLE/pi)


def assess(run):
    t,y = source(run)
    events = list(excursions(t,y))
    rows = []
    for idx,(old,op,cur) in enumerate(zip(events,events[1:],events[2:]), start=2):
        a, b = old["value"], op["value"]
        assert a*b<0 and cur["value"]*a>0
        span = abs(a-b)
        target,alt = cur["turn"],cur["alt"]
        lo,hi = cur["start"],cur["stop"]
        d = 2*(a-y)/(a-b)
        row = dict(run=run, turn=idx, direction="bottom" if a>0 else "top", span_px=span,
                   primary=int(span>=12), old_pole_px=a, old_other_px=b, pole_px=cur["value"],
                   miss_on_diameter=2*(a-cur["value"])/(a-b), observed_s=target, alt_s=alt,
                   left_s=cur["left"],right_s=cur["right"], first=cur["first"],last=cur["last"],
                   issued=None, lead_ms=None, q_in=None, h_in=None, s_in=None,
                   q_out=None, h_out=None, s_out=None, in_ms=None, out_ms=None, mismatch_ms=None,
                   before_ok=0, after_ok=0, status="unreached")
        forecasts = dict.fromkeys(AFTER+BEFORE)
        # Find first available trigger on the stream. Do not use the target value.
        hits = np.flatnonzero((d[lo-1:hi-1]>.25)&(d[lo:hi]<=.25))
        if len(hits):
            i = int(lo+hits[0])
            pred = incoming(t[:i+1],y[:i+1],old,op,i)
            if pred is not None:
                # A prediction is counted as advance only before the first extreme sample.
                row.update({key:pred[key] for key in ("issued","q_in","h_in","s_in")})
                row["lead_ms"] = (target-t[pred["issued"]])*1000
                row["before_ok"] = int(pred["issued"] < cur["first"])
                row["status"] = "advance" if row["before_ok"] else "late"
                forecasts.update({key:pred[key] for key in BEFORE})
                for key,mark in MARKS:
                    out = np.flatnonzero((d[i:hi]<=mark)&(d[i+1:hi+1]>mark))
                    if len(out):
                        row[key+"_out"] = time_at(t,d,i+int(out[0])+1,mark)
                if all(row[k+"_out"] is not None and row[k+"_in"] < target < row[k+"_out"]
                       for k,_ in MARKS):
                    row["after_ok"] = 1
                    for (key,_),method in zip(MARKS,("quarter","half","three_quarters")):
                        forecasts[method] = (row[key+"_in"]+row[key+"_out"])/2
                    forecasts["matched"] = (forecasts["quarter"]+forecasts["half"])/2
                    forecasts["equilibrium"] = (cur["left"]+cur["right"])/2
                    row["in_ms"] = (row["q_in"]-row["h_in"])*1000
                    row["out_ms"] = (row["h_out"]-row["q_out"])*1000
                    row["mismatch_ms"] = abs(row["in_ms"]-row["out_ms"])
        for key,estimate in forecasts.items():
            row[key+"_s"] = estimate
            row[key+"_error_ms"] = None if estimate is None else (estimate-target)*1000
        rows.append(row)
    info=dict(run=run, samples=len(t), duration_s=t[-1]-t[0],median_dt_ms=median(np.diff(t))*1000,
              complete_turns=len(events), warmup=2, candidates=len(rows))
    return rows,info


def report(out, runs):
    out.mkdir(exist_ok=False)
    rows, counts, scores, totals = [], [], [], []
    for run in runs:
        batch,info = assess(run)
        rows.extend(batch)
        main = [r for r in batch if r["primary"]]
        counts.append(dict(**info, main=len(main), low=len(batch)-len(main),
                           after=sum(r["after_ok"] for r in main), before=sum(r["before_ok"] for r in main),
                           late=sum(r["status"]=="late" for r in main),
                           unreached=sum(r["status"]=="unreached" for r in main)))
        for group in ("main","top","bottom","low"):
            for mode,methods in (("after",AFTER),("before",BEFORE)):
                kept = [r for r in batch if r[mode+"_ok"] and
                        r["primary"]==int(group!="low") and group in ("main","low",r["direction"])]
                if not kept:
                    continue
                for method in methods:
                    errs = [r[method+"_error_ms"] for r in kept]
                    scores.append(dict(run=run,group=group,mode=mode,method=method,n=len(kept),
                               mae_ms=mean(map(abs,errs)), median_abs_ms=median(map(abs,errs)),
                               bias_ms=mean(errs), in_frame=mean(int(abs(e)<=33.3) for e in errs),
                               alt_mae_ms=1000*mean(abs(r[method+"_s"]-r["alt_s"]) for r in kept)))
    for group in ("main","top","bottom","low"):
        for mode,methods in (("after",AFTER),("before",BEFORE)):
            selected = [s for s in scores if s["group"]==group and s["mode"]==mode]
            ref = [s["mae_ms"] for s in selected if s["method"]==methods[0]]
            if not ref:
                continue
            for method in methods:
                byrun = [s for s in selected if s["method"]==method]
                total = dict(group=group,mode=mode,method=method,runs=len(byrun),
                             n=sum(s["n"] for s in byrun), **{k:mean(s[k] for s in byrun)
                                 for k in ("mae_ms","median_abs_ms","bias_ms","in_frame","alt_mae_ms")},
                             first_method_wins=sum(int(r<s["mae_ms"]) for r,s in zip(ref,byrun)))
                totals.append(total)
                if group=="main":
                    print(method,total["n"],"MAE, bias, alt, wins",*(round(total[k],3) for k in
                          ("mae_ms","bias_ms","alt_mae_ms","first_method_wins")))
    for name,data in (("turns",rows),("counts",counts),("by_run",scores),("scores",totals)):
        save(out/(name+".csv"),data)
    with (out/"inputs.json").open("x",encoding="utf8") as f:
        json.dump(hashes(),f,indent=2)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage",choices=["setup","repeat"])
    p.add_argument("out",type=Path)
    options = p.parse_args()
    if options.stage=="repeat":
        assert hashes()==json.loads((HERE/"pilot"/"inputs.json").read_text(encoding="utf8"))
    report(options.out,[0] if options.stage=="setup" else range(1,16))
