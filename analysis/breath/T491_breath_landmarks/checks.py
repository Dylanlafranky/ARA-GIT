"""Recheck held-out timing, compare by person, and test an extra historical baseline."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from fetch import ROOT
from motion import analyse, check_prefix, LEAD
from shape import program
from test import HERE, write, digest, hashes


def read(path):
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def audit(base,cache,out):
    out.mkdir(exist_ok=False)
    for stage in ("development","confirmation"):
        lock=json.loads((base/stage/"frozen.json").read_text())
        assert lock["program"]==hashes()
        assert lock["scores"]==digest(base/stage/"summary.csv")
    profile=json.loads((base/"shape_train"/"timing.json").read_text())
    assert profile["program"]==program()
    rng=np.random.default_rng(491)
    comparisons=[]
    extra=[]
    for stage in ("shape_revisit","shape_later"):
        scores = read(base/stage/"evaluation.csv")
        for direction in ("both","rise","fall"):
            def hit(m):
                return {r["record"]: float(r["rate"]) for r in scores
                    if r["direction"]==direction and r["method"]==m and float(r["mark"])==1}
            shape=hit("shape")
            for ref in ("circle","repeat"):
                baseline=hit(ref)
                diff=np.array([100*(shape[k]-baseline[k]) for k in sorted(shape)])
                assert len(diff)==20
                interval=np.percentile(rng.choice(diff,size=(20000,len(diff))).mean(axis=1),[2.5,97.5])
                comparisons.append(dict(stage=stage,direction=direction,reference=ref,
                    gain_pp=np.mean(diff),wins=int(sum(diff>0)),ties=int(sum(diff==0)),
                    lower_pp=interval[0],upper_pp=interval[1],
                    without_gap_pp=np.mean([100*(shape[k]-baseline[k]) for k in shape if k!="f2y09"])))
        if stage=="shape_later":
            for meta in read(base/stage/"inputs.csv"):
                name=meta["record"]
                fs=int(meta["fs"])
                path=cache/"later"/(name+".npy")
                assert digest(path)==meta["sha256"]
                d,p,y=analyse(np.load(path,allow_pickle=False),fs)
                check=check_prefix(d,p,y,fs)
                j=d["idx"]
                # Recreate the 1.00 estimate directly from the remaining fractions.
                tau=np.where(d["high"],profile["coeff"]["rise"]["rem19"],
                             profile["coeff"]["fall"]["rem19"])
                timing=d["cross"][:,19]+d["prior_same"]*tau
                lead=d["available"][:,19]
                ok=(lead>=LEAD)&(abs(timing-d["turn"])<=.25)
                expected=next(int(r["success"]) for r in scores if r["direction"]=="both"
                         and r["method"]=="shape" and float(r["mark"])==1 and r["record"]==name)
                assert ok.sum()==expected
                # Additional zero-landmark predictor. At departure repeat the median
                # of the previous three half-cycles in this direction.
                tt=np.array([s.time for s in p])
                med=np.median(np.vstack([tt[j-i]-tt[j-i-1] for i in (2,4,6)]),axis=0)
                err=med-d["duration"]
                control=(d["base_lead"]>=LEAD)&(np.abs(err)<=.25)
                # Recompute the forecasts for a subset free of short/long excursions.
                # This window is retrospective, not a condition used for forecasting.
                typical=(d["duration"]>=.5)&(d["duration"]<=5)
                extra.append(dict(record=name,prefix_checks=check,n=len(j),typical=int(typical.sum()),
                    adjusted=ok.mean(),median_repeat=control.mean(),adjusted_typical=ok[typical].mean(),
                    median_typical=control[typical].mean(), lead=np.mean(lead[lead>=LEAD])))
    write(out/"paired_comparisons.csv",comparisons)
    write(out/"audit.csv",extra)
    print("Later group, mean by person")
    for k in list(extra[0])[1:]:
        print(k,(sum if k in ("n","prefix_checks","typical") else np.mean)([r[k] for r in extra]))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    parser.add_argument("--base",type=Path,default=HERE)
    parser.add_argument("--cache",type=Path,default=ROOT)
    args=parser.parse_args()
    audit(args.base,args.cache,args.out)
