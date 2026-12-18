"""Cache only the respiration channel, minutes 30 to 40 of Fantasia 1.0.0."""
import argparse
import hashlib
import time
from pathlib import Path

import numpy as np
import wfdb

RECORDS = [f"f{k}{age}{i:02}" for k in (1,2) for age in "yo" for i in range(1,11)]
FS, START, END = 250, 30*60, 40*60
ROOT = Path(__file__).resolve().parents[5] / "_data_cache" / "fantasia_T491"


def resp(record):
    hdr = wfdb.rdheader(record, pn_dir="fantasia/1.0.0")
    fs = int(hdr.fs)
    assert fs == hdr.fs and hdr.sig_len >= END*fs, (hdr.fs,hdr.sig_len)
    r = wfdb.rdrecord(record, pn_dir="fantasia/1.0.0", sampfrom=START*fs, sampto=END*fs,
                      channel_names=["RESP"], physical=False)
    assert r.fs == fs and r.sig_name == ["RESP"], (r.fs,r.sig_name)
    assert r.d_signal.shape == ((END-START)*fs,1), r.d_signal.shape
    assert r.adc_gain[0] > 0 and r.fmt[0] in ("16","212"), (r.adc_gain,r.fmt)
    x = r.d_signal[:,0].astype("<i2")
    assert not np.any(x=={"16":-32768,"212":-2048}[r.fmt[0]]), "missing sample"
    return x


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--cache", type=Path, default=ROOT)
    p.add_argument("--group", choices=["f1","f2","all"],default="all")
    args = p.parse_args()
    args.cache.mkdir(exist_ok=True,parents=True)
    failed = []
    for rid in RECORDS:
        if args.group!="all" and not rid.startswith(args.group):
            continue
        path = args.cache/(rid+".npy")
        if path.exists():
            continue
        try:
            for attempt in range(3):
                try:
                    data = resp(rid)
                    break
                except (AssertionError,ValueError):
                    raise
                except Exception:
                    if attempt==2:
                        raise
                    time.sleep(2+attempt*4)
            with path.open("xb") as f:
                np.save(f,data,allow_pickle=False)
            print(rid,len(data),hashlib.sha256(data.tobytes()).hexdigest()[:12],flush=True)
        except Exception as error:
            print(rid,type(error).__name__,str(error)[:240],flush=True)
            failed.append(rid)
            if len(failed)>=7:
                break
    if failed:
        raise SystemExit(f"Could not read {failed}")
