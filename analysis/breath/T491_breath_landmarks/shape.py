"""T491B. Estimate direction-specific timing in f1, then check a separate interval."""
import argparse
import json
from pathlib import Path

import numpy as np

from fetch import ROOT, RECORDS
from motion import analyse, MARK, MAIN, LEAD, arrival
from test import HERE, hashes, digest, write, avg

DIRECTIONS = ("rise","fall")


def program():
    return dict(**hashes(),**{f:digest(HERE/f) for f in ("PLAN_B.md","shape.py","later_data.py")})


def profiles(record,d,points,y,fs):
    rows = []
    for i in d["idx"]:
        start,end = points[i-1:i+1]
        dt = end.time-start.time
        assert end.first>start.last
        # Local height is 0 to 1 in direction of travel. Keep actual and initial rulers separate.
        f = (y[start.last:end.first+1]-start.value)/(end.value-start.value)
        u = (np.arange(start.last,end.first+1)/fs-start.time)/dt
        mid = np.interp(.5,u,f)
        direction = "rise" if end.value>start.value else "fall"
        at = np.interp(1-MARK[MAIN]/2,np.maximum.accumulate(f),u)
        rows.append(dict(record=record,direction=direction,seconds=dt,
                         midpoint_position=2*mid if direction=="rise" else 2-2*mid,
                         midpoint_time=at[-1],**{"rem"+str(k):1-a for k,a in zip(MAIN,at)}))
    for direction in DIRECTIONS:
        block = [r for r in rows if r["direction"]==direction]
        yield dict(record=record,direction=direction,n=len(block),
                   **{k:float(np.median([r[k] for r in block])) for k in list(rows[0])[2:]})


def compare(record,d,coeff):
    for direction in (*DIRECTIONS,"both"):
        group = np.ones(len(d["idx"]),dtype=bool) if direction=="both" else d["high"]==(direction=="rise")
        for k in MAIN:
            scale = np.where(d["high"],coeff["rise"]["rem"+str(k)],coeff["fall"]["rem"+str(k)])
            adjusted = d["cross"][:,k]+scale*d["prior_same"]-d["turn"]
            lead = d["available"][:,k]
            for name,err in (("shape",adjusted),("circle",d["same"][:,k]),("linear",d["line"][:,k]),
                             ("repeat",d["repeat"]),("opposite",d["opposite"][:,k])):
                avail = d["base_lead"] if name=="repeat" else lead
                eligible = group & (avail>=LEAD)
                success = eligible & (abs(err)<=.25)
                yield dict(record=record,direction=direction,mark=MARK[k],method=name,
                           n=int(group.sum()),available=int(eligible.sum()),success=int(success.sum()),
                           rate=avg(success[group]),coverage=avg(eligible[group]),
                           mae=avg(abs(err[eligible])),bias=avg(err[eligible]))


def study(stage,out,cache,lock):
    out.mkdir(exist_ok=False)
    if stage!="train":
        frozen = json.loads((lock/"timing.json").read_text())
        assert frozen["program"]==program()
        coeff = frozen["coeff"]
    ids = [x for x in RECORDS if x.startswith("f1" if stage=="train" else "f2")]
    directory = cache/"later" if stage=="later" else cache
    shape, scores, inputs = [], [], []
    for name in ids:
        path = directory/(name+".npy")
        x = np.load(path,allow_pickle=False)
        fs = len(x)//600
        assert len(x)==600*fs and fs in (250,333)
        d,p,y = analyse(x,fs)
        shape.extend(profiles(name,d,p,y,fs))
        inputs.append(dict(record=name,fs=fs,n=len(d["idx"]),sha256=digest(path)))
        if stage!="train":
            scores.extend(compare(name,d,coeff))
            if stage=="later":
                assert digest(path)!=digest(cache/path.name)
    write(out/"profiles.csv",shape)
    write(out/"inputs.csv",inputs)
    medians = {di:{key:float(np.median([r[key] for r in shape if r["direction"]==di]))
                   for key in list(shape[0])[3:]} for di in DIRECTIONS}
    print(stage,sum(x["n"] for x in inputs),medians)
    if stage=="train":
        (out/"timing.json").write_text(json.dumps(dict(program=program(),coeff=medians),indent=2),encoding="utf8")
    else:
        write(out/"evaluation.csv",scores)
        summary = []
        for di in (*DIRECTIONS,"both"):
            for mark in MARK[MAIN]:
                for name in ("shape","circle","linear","repeat","opposite"):
                    batch = [r for r in scores if r["direction"]==di and r["mark"]==mark and r["method"]==name]
                    assert len(batch)==20
                    row = dict(direction=di,mark=mark,method=name,**{k:sum(r[k] for r in batch)
                               for k in ("n","available","success")},**{k:np.nanmean([r[k] for r in batch])
                               for k in ("rate","coverage","mae","bias")})
                    summary.append(row)
                    if mark==1 and name!="linear":
                        print(di,name,*(round(row[k],4) for k in ("rate","mae","bias")))
        write(out/"summary.csv",summary)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["train","revisit","later"])
    parser.add_argument("out",type=Path)
    parser.add_argument("--cache",type=Path,default=ROOT)
    parser.add_argument("--lock",type=Path,default=HERE/"shape_train")
    args=parser.parse_args()
    study(args.stage,args.out,args.cache,args.lock)

