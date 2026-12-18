"""Separate replication interval. Store only RESP at native sampling rates outside Git."""
import argparse
from pathlib import Path
import time

import numpy as np
import wfdb

from fetch import RECORDS, ROOT


def later(rid,cache):
    # The first excerpt already checked the sampling rate against each header.
    fs = len(np.load(cache/(rid+".npy"),allow_pickle=False))//600
    r = wfdb.rdrecord(rid,pn_dir="fantasia/1.0.0",sampfrom=70*60*fs,sampto=80*60*fs,
                      channel_names=["RESP"],physical=False)
    assert r.fs==fs and r.sig_name==["RESP"] and r.d_signal.shape==(600*fs,1)
    assert r.adc_gain[0]>0 and r.fmt[0] in ("16","212")
    x=r.d_signal[:,0].astype("<i2")
    assert not np.any(x=={"16":-32768,"212":-2048}[r.fmt[0]])
    return x


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--cache",type=Path,default=ROOT)
    args=p.parse_args()
    dest=args.cache/"later"
    dest.mkdir(exist_ok=True)
    failed=[]
    for rid in RECORDS:
        if not rid.startswith("f2") or (dest/(rid+".npy")).exists():
            continue
        for j in range(3):
            try:
                raw=later(rid,args.cache)
                break
            except Exception as exc:
                print(rid, str(exc)[:200],flush=True)
                time.sleep(2+4*j)
        else:
            failed.append(rid)
            continue
        with (dest/(rid+".npy")).open("xb") as f:
            np.save(f,raw,allow_pickle=False)
        print(rid,len(raw),flush=True)
    if failed:
        raise SystemExit(f"Missing {failed}")
