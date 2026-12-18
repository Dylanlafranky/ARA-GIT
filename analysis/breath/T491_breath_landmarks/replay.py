"""Re-run T491 and T491B from cached inputs and audit the selected marker on raw prefixes."""
import argparse
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from fetch import ROOT
import test
import shape
import checks
from motion import trailing, turns, arrival, durations, LEAD


def prefixes(base,cache):
    coeff=json.loads((base/"shape_train"/"timing.json").read_text())["coeff"]
    count=0
    for row in checks.read(base/"shape_later"/"inputs.csv"):
        fs=int(row["fs"])
        raw=np.load(cache/"later"/(row["record"]+".npy"),allow_pickle=False)
        y=trailing(raw,fs,.20)
        peaks=list(turns(y,fs,.20))
        valid=[]
        for j in range(7,len(peaks)):
            origin=peaks[j-1]
            target=peaks[j]
            if origin.first<60*fs:
                continue
            at,issued=arrival(y[:target.first+1],fs,peaks[j-2],origin)
            if target.time-issued[-1]>=LEAD:
                direction="rise" if target.value>origin.value else "fall"
                when=at[-1]+coeff[direction]["rem19"]*(peaks[j-2].time-peaks[j-3].time)
                valid.append((j,round(issued[-1]*fs),when))
        # Cut the unprocessed record at the first, middle and last valid issue times.
        for j,index,expected in (valid[0],valid[len(valid)//2],valid[-1]):
            w=trailing(raw[:index+1],fs,.20)
            history=list(turns(w,fs,.20))
            assert len(history)==j
            at,issued=arrival(w,fs,*history[-2:])
            # At this instant the coming direction is known from the two previous turns.
            direction="rise" if history[-2].value>history[-1].value else "fall"
            prediction=at[-1]+coeff[direction]["rem19"]*durations(history)[0]
            assert round(issued[-1]*fs)==index and abs(prediction-expected)<1e-10
            count+=1
    return count


def run(cache):
    with TemporaryDirectory() as tmp:
        base=Path(tmp)
        test.study("f1",base/"development",cache,None)
        test.study("f2",base/"confirmation",cache,base/"development")
        for stage,out in (("train","shape_train"),("revisit","shape_revisit"),("later","shape_later")):
            shape.study(stage,base/out,cache,base/"shape_train")
        checks.audit(base,cache,base/"validation")
        checks_done=0
        for f in base.rglob("*"):
            if f.is_file():
                source=test.HERE/f.relative_to(base)
                assert source.read_bytes()==f.read_bytes(), f.name
                checks_done+=1
        print("Identical outputs",checks_done,flush=True)
        print("Truncated raw traces verified at the ridge",prefixes(base,cache),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,default=ROOT)
    run(p.parse_args().cache)
