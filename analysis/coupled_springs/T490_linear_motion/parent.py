"""Supplementary T490 comparison using the most recent complete return for timing."""
from argparse import ArgumentParser
from pathlib import Path
from math import acos, pi
from statistics import mean

from linear import MARKS, source, excursions, assess, save


def compare(out):
    rows, summary = [], []
    for run in range(1,16):
        events = list(excursions(*source(run)))
        turns = assess(run)[0]
        for r in turns:
            j = r["turn"]
            if not r["before_ok"] or j<3:
                continue
            half = events[j-1]["turn"]-events[j-2]["turn"]
            period = events[j-1]["turn"]-events[j-3]["turn"]
            for key,mark in MARKS:
                angle = acos(1-mark)
                def error(duration):
                    return 1000*(r[key+"_in"]+duration*angle/(2*pi)-r["observed_s"])
                rows.append(dict(run=run, turn=j, mark=mark, half_ms=error(2*half),
                                 full_ms=error(period)))
    for key, mark in MARKS:
        selected = [row for row in rows if row["mark"]==mark]
        def by_run(k):
            return [mean(abs(r[k]) for r in selected if r["run"]==n) for n in range(1,16)]
        old,new = by_run("half_ms"),by_run("full_ms")
        summary.append(dict(mark=mark, n=len(selected), prior_half_mae_ms=mean(old),
                            prior_full_mae_ms=mean(new), full_wins=sum(int(a<b) for a,b in zip(new,old))))
        print(summary[-1])
    save(out/"parent_comparison.csv",summary)
    save(out/"parent_turns.csv",rows)


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("out", type=Path)
    compare(parser.parse_args().out)
