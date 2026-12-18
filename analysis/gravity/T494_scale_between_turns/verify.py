"""Numerical replay and input-column checks for the two inverse problems."""
import csv
import json
from unittest.mock import patch

import numpy as np

import annual
import bearings
import compare
import lunar_offset
import moon
import motion
from motion import HERE, MISSIONS, read_vectors
from fetch_moon import DATES


def verify_table(name,results):
    with (HERE/name).open(encoding="utf8") as f:
        saved=list(csv.DictReader(f))
    assert len(results)==len(saved)
    for row,old in zip(results,saved,strict=True):
        for k,v in row.items():
            if isinstance(v,str):
                assert v==old[k],(name,k,v,old[k])
            else:
                assert np.isclose(v,float(old[k]),rtol=1e-8,atol=1e-7),(name,k,v,old[k])
        assert all(k in row or not value for k,value in old.items())
    print(name,len(saved),"matched")


def no_positions(tag,velocity=True):
    assert velocity,tag
    return read_vectors(tag,True)


def no_moon_positions(tag,velocity=True):
    assert velocity or tag.endswith("_Earth"),tag
    return read_vectors(tag,velocity)


def main():
    with patch.object(motion,"read_vectors",no_positions):
        predictions=motion.predict()
    verify_table("estimates.csv",predictions)
    scores,old=compare.compare(predictions)
    verify_table("comparison.csv",scores)
    verify_table("same_rule.csv",old)
    verify_table("bearings.csv",bearings.check(predictions,scores))
    # Scaling every geocentric velocity changes the recovered length, leaving the clock alone.
    for m in MISSIONS:
        _,t,v=read_vectors(m)
        _,te,V=read_vectors(m+"_Earth")
        base=motion.estimate(t,v,te,V)
        scaled=motion.estimate(t,2*v,te,V)
        assert abs(scaled["gap_s"]-base["gap_s"])<1e-6
        assert abs(scaled["estimated_km"]/base["estimated_km"]-2)<1e-9
    assert all(abs(r["error_pct"])<1 for r in scores if r["spacing_s"]==10)
    print("Five clock and length scaling checks passed")
    with patch.object(lunar_offset,"read_vectors",no_moon_positions):
        recovered=[row for d in DATES for row in lunar_offset.update(d)]
    verify_table("lunar_estimates.csv",recovered)
    reference=[moon.calculate(d) for d in DATES]
    verify_table("moon.csv",reference)
    saved=json.loads((moon.EARLIER/"results"/"relative_scale.json").read_text(encoding="utf8"))
    for row in reference:
        assert row["common_epochs"] >= 144
        assert max(row["sun_max_diff_m"],row["moon_max_diff_m"])<.001
        ratio=next(a["turn"]["distance_ratio"] for a in saved.values() if a["turn"]["tdb"].startswith(row["day"]))
        assert abs(row["scale_at_turn"]-ratio)<1e-6
    reader=annual.read
    def guarded(year,body,cols):
        if body=="moon":
            assert set(cols).isdisjoint({1,2,3})
        return reader(year,body,cols)
    with patch.object(annual,"read",guarded):
        series={y:annual.predict(y) for y in (2016,2025)}
    rows=[row for year,group in series.items() for row in annual.score(year,group)]
    verify_table("annual.csv",rows)
    for days in (3,9):
        cases=[r for r in rows if r["days"]==days]
        usable=[r for r in cases if r["status"]=="ok"]
        err=[abs(x["final_km"]-x["reference_km"]) for x in usable]
        print("Window",days,"days each side.",len(usable),"of",len(cases),
              "results. Median error (km)",np.median(err),"max",max(err))
    print("All input hashes and column access checks passed.")


if __name__=="__main__":
    main()

