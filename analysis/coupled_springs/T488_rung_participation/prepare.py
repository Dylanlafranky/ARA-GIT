"""Generate the input and prediction archive before opening any targets."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from predict import forecast
from wire import HERE, ELEMENTS, LAYOUTS, cases


def save(path, rows):
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hashes(out):
    return {p.name: digest(p) for p in [HERE/"PLAN.md", HERE/"prepare.py",
            HERE/"wire.py", HERE/"predict.py", ELEMENTS/"mechanics.py",
            out/"markers.csv", out/"predictions.csv"]}


def marks(spring, state, label):
    # Suppress solver roundoff far below any physical resolution.
    return {f"{label}{2*i}": round(float(v), 8) for i, v in enumerate(spring.z(state))}


def prepare(out):
    out.mkdir(exist_ok=False)
    inputs, predictions = [], []
    for key, mesh, label, group, setting, spring, u in cases():
        # Linear static equilibrium scales exactly for the lighter end pull.
        z = marks(spring, u, "z")
        ref = marks(spring, spring.base*.5, "b")
        inputs.append(dict(case=key, mesh=mesh, wire=label, group=group,
                           setting=setting, **z, **ref))
        for result in forecast(list(z.values()), list(ref.values()), LAYOUTS[label]):
            predictions.append(dict(case=key, **result))
    assert len(inputs) == 144 and len(predictions) == 1296
    save(out/"markers.csv", inputs)
    save(out/"predictions.csv", predictions)
    with (out/"freeze.json").open("x", encoding="utf-8") as f:
        json.dump(hashes(out), f, indent=2)
    print(len(inputs), "marker sets and", len(predictions), "predictions recorded.")
    print(hashes(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("out", type=Path)
    prepare(parser.parse_args().out)
