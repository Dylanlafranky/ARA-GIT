"""Use the existing Fantasia RESP reader for f1 minutes 70–80. Never replace data."""
from concurrent.futures import ThreadPoolExecutor
import time

import numpy as np

from curve import ROOT
from later_data import later
from fetch import RECORDS

CACHE = ROOT.parent / "fantasia_T492"
GROUP = [rid for rid in RECORDS if rid.startswith("f1")]


def download(rid):
    path = CACHE / (rid + ".npy")
    if path.exists():
        return rid + " cached"
    for attempt in range(3):
        try:
            signal = later(rid, ROOT)
            break
        except AssertionError:
            return rid + " excluded by channel, length or missing-sample check"
        except Exception as exc:
            if attempt == 2 or any(x in str(exc).lower() for x in
                                   ("resolve", "connection refused", "getaddrinfo", "denied")):
                raise
            time.sleep(2+attempt*2)
    with path.open("xb") as f:
        np.save(f, signal, allow_pickle=False)
    return rid + " saved"


if __name__ == "__main__":
    CACHE.mkdir(exist_ok=True)
    print(download(GROUP[0]), flush=True)
    with ThreadPoolExecutor(max_workers=3) as executor:
        for message in executor.map(download, GROUP[1:]):
            print(message, flush=True)

