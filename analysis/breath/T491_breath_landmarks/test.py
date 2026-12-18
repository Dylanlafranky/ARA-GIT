"""T491. Separate development and evaluation groups, preserving the denominators."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from fetch import RECORDS, ROOT, END, START
from motion import analyse, check_prefix, MARK, MAIN, MODES, TOLS, LEAD

HERE = Path(__file__).resolve().parent
SETTINGS = (("main",.20,.20),("brief",.08,.20),("larger",.20,.30))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes():
    return {f:digest(HERE/f) for f in ("motion.py","test.py","PLAN.md","fetch.py")}


def write(path,rows):
    with path.open("x",encoding="utf8",newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def avg(x):
    return float(np.mean(x)) if len(x) else np.nan


def score(record,setting,d):
    avail = d["available"]>=LEAD
    common = avail[:,MAIN].all(axis=1)
    for direction in ("both","high","low"):
        keep = np.full(len(common),True) if direction=="both" else d["high"]==(direction=="high")
        for method in (*MODES,"repeat"):
            for k in (range(len(MARK)) if method!="repeat" else [None]):
                if k is None:
                    e = d["repeat"]
                    lead = d["base_lead"]
                else:
                    e = d[method][:,k]
                    lead = d["available"][:,k]
                ok = (lead>=LEAD)&keep
                comparable = common&keep&ok
                yield dict(record=record,setting=setting,direction=direction,method=method,
                           mark=0 if k is None else round(MARK[k],2),turns=int(keep.sum()),
                           reached=avg(np.isfinite(lead[keep])),advance=avg(ok[keep]),
                           n_advance=int(ok.sum()),lead_s=avg(lead[ok]),mae=avg(abs(e[ok])),
                           bias=avg(e[ok]),n_common=int(comparable.sum()),
                           common_mae=avg(abs(e[comparable])),common_bias=avg(e[comparable]),
                           **{"hit"+str(round(tol*1000)):avg(ok[keep] & (abs(e[keep])<=tol))
                              for tol in TOLS})


def diagnostics(record,d):
    for direction in ("both","high","low"):
        keep = np.ones(len(d["turn"]),dtype=bool)
        if direction!="both":
            keep &= d["high"]==(direction=="high")
        paired = keep & d["right"]
        good = paired & np.isfinite(d["paired"])
        tag = dict(record=record,direction=direction)
        yield dict(**tag,category="paired",n=int(paired.sum()),usable=int(good.sum()),
                   coverage=avg(good[paired]),late_fraction=avg(d["paired"][good]>0),
                   bias=avg(d["paired"][good]),mae=avg(abs(d["paired"][good])),
                   duration=avg(d["duration"][keep]))
        for name,mask in (("short",d["span"]<.90),("stable",abs(d["span"]-1)<=.10+1e-12),
                          ("long",d["span"]>1.10)):
            subset = keep&mask
            ok = subset & (d["available"][:,9]>=LEAD)
            e = d["same"][ok,9]
            yield dict(**tag,category=name,n=int(subset.sum()),usable=int(ok.sum()),
                       coverage=avg(ok[subset]),late_fraction=avg(e>0),bias=avg(e),mae=avg(abs(e)),
                       duration=avg(d["duration"][subset]))


def aggregate(rows):
    grouped = {}
    for r in rows:
        key = tuple(r[k] for k in ("setting","direction","method","mark"))
        grouped.setdefault(key,[]).append(r)
    out = []
    for tag,group in grouped.items():
        items = dict(zip(("setting","direction","method","mark"),tag))
        for k in list(group[0])[5:]:
            numbers = [r[k] for r in group if np.isfinite(r[k])]
            items[k] = sum(numbers) if k in ("turns","n_advance","n_common") else avg(numbers)
        out.append(items)
    return out


def study(stage,out,cache,lock):
    if stage=="f2":
        sealed = json.loads((lock/"frozen.json").read_text())
        assert sealed["program"]==hashes()
        assert sealed["scores"]==digest(lock/"summary.csv")
    out.mkdir(exist_ok=False)
    inputs,rows,diag,events = [],[],[],[]
    for record in RECORDS:
        if not record.startswith(stage):
            continue
        path = cache/(record+".npy")
        raw = np.load(path,allow_pickle=False)
        fs = len(raw)//(END-START)
        assert len(raw)==fs*(END-START) and fs in (250,333)
        for setting,width,threshold in SETTINGS:
            data,turns,y = analyse(raw,fs,width,threshold)
            rows.extend(score(record,setting,data))
            if setting=="main":
                checks = check_prefix(data,turns,y,fs)
                inputs.append(dict(record=record,fs=fs,sha256=digest(path),prefix_checks=checks,
                                   n=len(data["turn"])))
                diag.extend(diagnostics(record,data))
                for i in range(len(data["turn"])):
                    events.append(dict(record=record,**{k:v[i] for k,v in data.items() if v.ndim==1},
                                       **{k+str(round(100*MARK[j])):data[k][i,j]
                                          for j in MAIN for k in ("cross","available",*MODES)}))
        print(record,fs,len(data["turn"]),"in last sensitivity",flush=True)
    summary = aggregate(rows)
    main = [r for r in summary if r["direction"]=="both" and r["setting"]=="main"
            and r["mark"] in MARK[MAIN]]
    selected = max((r for r in main if r["method"]=="same"),key=lambda r:r["hit250"])["mark"]
    for name,table in (("scores",rows),("summary",summary),("inputs",inputs),
                        ("diagnostics",diag),("turns",events)):
        write(out/(name+".csv"),table)
    manifest=dict(program=hashes(),scores=digest(out/"summary.csv"),stage=stage,
                  selected=selected if stage=="f1" else sealed["selected"],best_here=selected,
                  prefix_checks=sum(r["prefix_checks"] for r in inputs))
    (out/"frozen.json").write_text(json.dumps(manifest,indent=2),encoding="utf8")
    print(manifest)
    for r in main:
        if r["method"]=="same":
            print(r["mark"], *(round(r[k],4) for k in ("advance","hit250","mae","common_mae")))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage", choices=["f1","f2"])
    parser.add_argument("out",type=Path)
    parser.add_argument("--cache",type=Path,default=ROOT)
    parser.add_argument("--lock",type=Path,default=HERE/"development")
    args=parser.parse_args()
    study(args.stage,args.out,args.cache,args.lock)

