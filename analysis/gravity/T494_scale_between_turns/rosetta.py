"""Optional retrieval. Keep new Horizons tables separate from the T493 inputs."""
from datetime import datetime
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "T493_gravity_assists"
NEW = HERE / "data"
ROSETTA = {"Rosetta2005":"2005-03-04 22:10", "Rosetta2007":"2007-11-13 20:58",
           "Rosetta2009":"2009-11-13 07:46"}

if __name__ == "__main__":
    sys.path.insert(0,str(PRIOR))
    import fetch
    NEW.mkdir(exist_ok=True)
    fetch.DATA = NEW
    for mission,stamp in ROSETTA.items():
        mid = datetime.fromisoformat(stamp)
        fetch.fetch(mission, -226, 399, mid, 10)
        fetch.fetch(mission+"_Earth", 399, 10, mid, 120)

