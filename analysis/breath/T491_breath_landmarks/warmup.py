"""Repair only the fixed f2y09 warm-up gap flagged by later_data.py, before scoring."""
import argparse
from pathlib import Path

import numpy as np
import wfdb

from fetch import ROOT

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,default=ROOT)
    args=p.parse_args()
    dst=args.cache/"later"/"f2y09.npy"
    dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():
        raise SystemExit("No change to existing file")
    r=wfdb.rdrecord("f2y09",pn_dir="fantasia/1.0.0",sampfrom=70*60*250,sampto=80*60*250,
                    channel_names=["RESP"],physical=False)
    assert r.sig_name==["RESP"] and r.fs==250 and r.fmt==["212"] and r.d_signal.shape==(150000,1)
    x=r.d_signal[:,0].astype("<i2")
    assert np.array_equal(np.flatnonzero(x==-2048),np.arange(11252,11312))
    x[11252:11312]=x[11251]  # carry last valid level through 0.24 s, all before scoring
    with dst.open("xb") as f:
        np.save(f,x,allow_pickle=False)
