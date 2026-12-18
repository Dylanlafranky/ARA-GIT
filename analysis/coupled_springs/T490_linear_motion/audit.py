"""Follow-up to T490. Identical turns for timing comparisons, explicit overlap checks."""
import argparse
from pathlib import Path
from math import acos, pi
from statistics import mean, median

import numpy as np

from linear import source, excursions, save, assess, time_at, AFTER, BEFORE


def run_checks(out):
    turns, by_run, summary = [], [], []
    for run in range(1,16):
        t, y = source(run)
        ext = list(excursions(t,y))
        data, _ = assess(run)
        for r in data:
            j = r["turn"]
            prev, opp, event = ext[j-2:j+1]
            a,b = prev["value"],opp["value"]
            d = 2*(a-y)/(a-b)
            if r["after_ok"]:
                # No sampled frame at any tied extreme can be used by either pair.
                clean = (t[event["first"]-1] >= r["q_in"] and
                         r["q_out"] >= t[event["last"]+1])
            else:
                clean = False
            tag = dict(run=run,turn=j,direction=r["direction"],strict=int(clean),
                       before=r["before_ok"],after=r["after_ok"],lead_ms=r["lead_ms"],
                       inward=r["in_ms"],outward=r["out_ms"],mismatch=r["mismatch_ms"],
                       paired_err=r["matched_error_ms"],equilibrium_err=r["equilibrium_error_ms"],
                       beyond_one= int(abs(r["miss_on_diameter"])>1))
            est = {}
            for name,x in (("quarter",.25),("half",.5),("three_quarters",.75),("middle",1.)):
                k = opp["last"]
                ix = np.flatnonzero((d[k:-1]>x)&(d[k+1:]<=x))
                err,lead = None,None
                if len(ix):
                    i = k+1+int(ix[0])
                    issued = max(i,opp["stop"])
                    if issued<event["first"]:
                        crossing = time_at(t,d,i,x)
                        estimate = crossing+(opp["turn"]-prev["turn"])*acos(1-x)/pi
                        lead = 1000*(event["turn"]-t[issued])
                        err = 1000*(estimate-event["turn"])
                        if name=="quarter" and r["before_ok"]:
                            assert abs(err-r["old_rate_error_ms"]) < 1e-8
                est[name+"_ms"],est[name+"_lead_ms"] = err,lead
            if r["before_ok"]:
                assert all(v is not None for v in est.values())
                # Independent crossing calculation from an actual prefix.
                end = r["issued"]
                prefix = list(excursions(t[:end+1],y[:end+1]))
                assert len(prefix)==j
                assert prefix[-1]==opp and prefix[-2]==prev
                cut = d[opp["last"]:end+1]
                cnt = int(np.flatnonzero((cut[:-1]>.5)&(cut[1:]<=.5))[0]+1)+opp["last"]
                start = time_at(t,d,cnt,.5)
                elapsed = r["q_in"]-start
                assert abs(r["circle_s"]-(start+elapsed*(pi/3)/(pi/3-acos(.75))))<1e-10
            turns.append(dict(**tag,**est))
        group = [r for r in turns if r["run"]==run]
        after = [r for r in group if r["after"]]
        strict = [r for r in group if r["strict"]]
        before = [r for r in group if r["before"]]
        record = dict(run=run, n_after=len(after), n_strict=len(strict), n_before=len(before),
                      inward_ms=mean(r["inward"] for r in after),
                      outward_ms=mean(r["outward"] for r in after),
                      mismatch_ms=mean(r["mismatch"] for r in after),
                      strict_pair_ms=mean(abs(r["paired_err"]) for r in strict),
                      strict_equilibrium_ms=mean(abs(r["equilibrium_err"]) for r in strict))
        for key in ("quarter","half","three_quarters","middle"):
            record[key+"_mae_ms"] = mean(abs(r[key+"_ms"]) for r in before)
            record[key+"_lead_ms"] = mean(r[key+"_lead_ms"] for r in before)
        by_run.append(record)
    for key in by_run[0]:
        if key == "run":
            continue
        values = [r[key] for r in by_run]
        score = sum(values) if key.startswith("n_") else mean(values)
        summary.append(dict(metric=key, across_runs=score, low=min(values), high=max(values)))
        print(key, round(score,4))
    for name,rows in (("diagnostics",turns),("diagnostics_by_run",by_run),("diagnostic_summary",summary)):
        save(out/(name+".csv"),rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    run_checks(parser.parse_args().out)
