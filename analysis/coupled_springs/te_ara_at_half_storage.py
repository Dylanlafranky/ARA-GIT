"""Read the archived T482 simulations at release and at first half storage.

Retrospective check, 18 December 2026. Python standard library only.
Shares refer to the elastic energy still stored at each slice.
"""
import csv
from pathlib import Path


RESULTS = Path(__file__).resolve().parent / "T482_quarter_release" / "results"


def rows(name):
    with (RESULTS / name).open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream)


def at_half(path):
    """Interpolate physical amounts before computing ratios."""
    for a, b in zip(path, path[1:]):
        if a["x"] > 1 >= b["x"]:
            f = (a["x"] - 1) / (a["x"] - b["x"])
            return {k: a[k] + f * (b[k] - a[k]) for k in a}
    raise ValueError("No descending half-storage crossing")


def main():
    releases = {r["case"]: r for r in rows("releases_96.csv") if r["window_ms"] == "0"}
    events = {r["case"]: r for r in rows("overlap.csv")}
    paths = {case: [] for case in releases}
    for r in rows("paths.csv"):
        case = r.pop("case")
        paths[case].append({k: float(v) for k, v in r.items()})

    print("case          start%   half_ms    pair_x   half%   t_pair   t_rest"
          "   pair_uJ   loss_at_half_uW   loss_at_event_uW")
    for case, ref in releases.items():
        path = paths[case]
        start, half = path[0], at_half(path)
        u0 = float(ref["static_uJ"]) * float(ref["retained"])
        assert abs(start["x"] - 2) < 1e-8 and start["time_ms"] == 0
        assert abs(half["time_ms"] - float(ref["ridge_ms"])) < 0.0001
        assert half["time_ms"] < float(ref["time_ms"])
        start_share = (start["u4_uJ"] + start["u5_uJ"]) / u0
        pair = half["u4_uJ"] + half["u5_uJ"]
        share = pair / (u0 / 2)
        assert 0 < share < 1 and 0 < start_share < 1
        pair_x = 2 * half["u5_uJ"] / pair
        # Check the sensitivity to retaining only every second sample.
        coarse = at_half(path[::2])
        coarse_share = (coarse["u4_uJ"] + coarse["u5_uJ"]) / (u0 / 2)
        assert abs(coarse_share - share) < 0.0001
        loss = half["loss4_uW"] + half["loss5_uW"]
        event = events[case]
        event_loss = float(event["rate4_uW"]) + float(event["rate5_uW"])
        assert abs(event_loss - 2 * float(ref["power_uW"])) < 0.001
        print(f"{case:12} {100*start_share:7.3f} {half['time_ms']:9.6f}"
              f" {pair_x:9.6f} {100*share:7.3f} {2*share:8.5f} {2*(1-share):8.5f}"
              f" {pair:9.6f} {loss:17.3f} {event_loss:18.3f}")


if __name__ == "__main__":
    main()
