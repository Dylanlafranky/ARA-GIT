"""Make a compact reader archive from the checked editions and a standalone example.

Run after python -B build.py and node print_paper.cjs. Python 3.10+, stdlib.
The explicit allowlist below is the entire distribution. No other files are copied.
"""
import argparse
import csv
import gzip
from hashlib import sha256
from io import BytesIO, StringIO
import json
from math import hypot
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from verify_gravity import ROOT as G1
from mars_replay import close, require

HERE = Path(__file__).resolve().parent
PDF = HERE / "output/pdf/ARA_Framework.pdf"
DEST = HERE / "output/ARA_Framework_0.3.zip"


START_HERE = """The ARA framework
How a relationship becomes a whole

Dylan La Franchi, with Ai companions
Working paper 0.3, 20 December 2026

1. Open ARA_Hierarchy_Reader.html in a browser, or read ARA_Framework.pdf.
   Unpack the folder first. The HTML runs offline. Its evidence panels contain
   the longer arguments, comparisons, calculations and register. The PDF is a
   shorter reading edition. Its numbers marked Register refer to that same HTML.

2. For a first pass, hide the first tree ring, then restore it. Try the rolling
   contact twice at 0.4. Use the Mars example to see why two passes through the
   same reading can give different answers. The paper presents an open hypothesis.

3. Two optional checks run locally with Python 3.10 or later, standard library only.
   From this folder run

   python -B checks/verify_geometry.py
   python -B checks/mars_replay.py
   python -B checks/mars_replay.py --score

   The first command checks mathematical examples. The second estimates distance
   on every eligible MAVEN crossing, with and without the field correction. Only
   the third command uses the comparison distances. No network access is needed.

4. Without Python, open checks/crossings.csv to inspect the estimates and errors.
   Each row is one passage. Subtract the reference distance from each estimate.
   Take the median of the signed errors within each direction. To ask how large
   a typical error is, first take the absolute value of every error.

5. checks/SOURCES.txt describes the trajectory, physical model, known limitations
   and the original data request. sources.csv is the full paper's reference map.
   File paths in that map refer to the separate ARA repository. This reader package
   leaves out the remaining studies and the working conversations.
"""

MARS_NOTES = """Reproducing the Mars case in Figure 10

NASA/JPL Solar System Dynamics, Horizons System
https://ssd.jpl.nasa.gov/horizons/manual.html
Horizons generated the source ephemeris on 16 December 2026, Pasadena time.
Target MAVEN (-202), Mars centre (499), geometric states in ICRF axes.
TDB from 1 June 2016 00:00:00 to 3 June 2016 00:00:00 in ten-second steps.
The original Horizons header identifies MAVEN_merged. A new request may use
an updated orbit solution. The use of these data implies no endorsement.
https://ssd.jpl.nasa.gov/faq.html

The 17,281 epochs in velocities.csv.gz are the Julian dates and three velocity
components from the project's archived state vectors, in km/s. Leave the gzip
file compressed. The replay converts the velocities to m/s. The 22 radii in
reference.csv are the lengths in kilometres of the corresponding archived
position vectors. The reference file and crossings.csv are for scoring only.

Every crossing of 2.50 m/s^2 is located from acceleration estimated by a
five-point centred derivative. Use the first sample on the new side. The
state estimate uses five velocities over forty seconds. One additional
earlier velocity contributes to finding the crossing. This is a local
reconstruction with measurements on both sides, not a real-time forecast.

The spherical estimate uses the direction of acceleration and its rate of
change. The correction uses the assumed J2 coefficient 0.0019566, a 3396 km
reference radius, and the linear approximation to the direction of the pole
in the original G1 calculation. Evaluate the leading deviation from a spherical
field at the inferred position. This replay takes its directional derivative
analytically. The notebook used a centred numerical derivative. Source models

https://iopscience.iop.org/article/10.3847/1538-4357/aeaae3
https://naif.jpl.nasa.gov/pub/naif/toolkit_docs/MATLAB/req/frames.html
https://docs.poliastro.space/en/stable/autoapi/poliastro/core/perturbations/index.html#poliastro.core.perturbations.J2_perturbation

The hypothesis to be checked was improvement of most estimates and a drop in
median absolute error. The opposite signs were noticed afterwards. Velocities
and reference distances come from the same reconstructed orbit. This exercise
checks the calculation. It cannot validate a universal physical origin of gravity.

Source trail in the ARA project
analysis/gravity/connection_scale_G1_2026-12-17/
MAVEN_PLAN.md, maven.py, shape.py, data/maven/Mars.json and data/maven/Mars.csv.gz
results/maven_estimates.csv and results/maven.csv

SHA-256 of the uncompressed archived seven-column CSV
{digest}

Original Horizons request
{url}
"""


def encoded(text):
    return text.encode("utf-8")


def file_csv(header, records):
    output=StringIO(newline="")
    writer=csv.writer(output,lineterminator="\n")
    writer.writerow(header)
    writer.writerows(records)
    return encoded(output.getvalue())


def gzip_bytes(data):
    datafile=BytesIO()
    with gzip.GzipFile(filename="",mode="wb",fileobj=datafile,mtime=0) as f:
        f.write(data)
    return datafile.getvalue()


def example():
    source=G1/"data/maven"
    meta=json.loads((source/"Mars.json").read_text(encoding="utf8"))
    states=gzip.decompress((source/"Mars.csv.gz").read_bytes())
    require(sha256(states).hexdigest()==meta["sha256"],"Changed Horizons archive")
    require(meta["url"].startswith("https://ssd.jpl.nasa.gov/api/horizons.api?"),"Unexpected source")
    rows=list(csv.DictReader(StringIO(states.decode("ascii"))))
    require(len(rows)==17281,"Incomplete trajectory")
    columns=["jd_tdb","vx_km_s","vy_km_s","vz_km_s"]
    velocities=file_csv(columns,([r[k].strip() for k in columns] for r in rows))
    references, crossings=[],[]
    with (G1/"results/maven.csv").open(encoding="utf-8-sig",newline="") as f:
        for r in csv.DictReader(f):
            index=int(r["sample"])
            truth=hypot(*(float(rows[index][k]) for k in ("x_km","y_km","z_km")))
            close(truth,float(r["range_km"]))
            references.append((index,truth))
            before,after=float(r["S_km"]),float(r["corrected_km"])
            crossings.append((index,r["tdb"],r["branch"],before,after,truth,before-truth,after-truth))
    require(len(references)==22,"Reference length")
    return {
        "checks/velocities.csv.gz":gzip_bytes(velocities),
        "checks/reference.csv":file_csv(["sample","reference_distance_km"],references),
        "checks/crossings.csv":file_csv(["sample","time_tdb","branch","sphere_km","corrected_km",
                                          "reference_km","error_sphere_km","error_corrected_km"],crossings),
        "checks/SOURCES.txt":encoded(MARS_NOTES.format(digest=meta["sha256"],url=meta["url"])),
    }


def contents():
    result={
        "START_HERE.txt":encoded(START_HERE),
        "ARA_Hierarchy_Reader.html":(HERE/"ARA_Hierarchy_Reader.html").read_bytes(),
        "ARA_Framework.pdf":PDF.read_bytes(),
        "sources.csv":(HERE/"sources.csv").read_bytes(),
        "checks/verify_geometry.py":(HERE/"verify_geometry.py").read_bytes(),
        "checks/mars_replay.py":(HERE/"mars_replay.py").read_bytes(),
        **example()
    }
    for name,data in result.items():
        if not name.endswith((".pdf",".gz")):
            text=data.decode("utf-8").lower()
            require(not any(raw in text for raw in ("c:/users/", "c:\\users\\", "file:///", "f:/systemformula", "f:\\systemformula")),
                    "Absolute machine path in "+name)
    require(result["ARA_Framework.pdf"].startswith(b"%PDF-"),"Invalid reading edition")
    return result


def check_scripts(data):
    # Start with only the numeric inputs for estimation. Reference files arrive later.
    with TemporaryDirectory(prefix="ara_reader_") as tmp:
        root=Path(tmp)
        for k in ("verify_geometry.py","mars_replay.py","velocities.csv.gz"):
            (root/k).write_bytes(data["checks/"+k])
        def run(script,*options):
            return subprocess.run([sys.executable,"-I","-B",script,*options],check=True,
                                  cwd=root,stdout=subprocess.PIPE,encoding="ascii").stdout
        require("All geometry checks passed" in run("verify_geometry.py"),"Geometry replay")
        estimates=run("mars_replay.py")
        require("left unopened" in estimates,"Reference-free reconstruction")
        (root/"reference.csv").write_bytes(data["checks/reference.csv"])
        scores=run("mars_replay.py","--score")
        require(estimates.split("\n\n")[0]==scores.split("\n\n")[0],"Predictions changed after scoring")
        expected=[["rising","pull","11","-11.67","11.67","0.76","11"],
                  ["falling","pull","11","13.49","13.49","0.78","11"],
                  ["all","22","0.52","12.74","0.77","22"]]
        require([r.split() for r in scores.strip().splitlines()[-3:]]==expected,"Mars replay")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    subprocess.run([sys.executable,"-B","build.py","--check"],cwd=HERE,check=True)
    data=contents()
    check_scripts(data)
    if not args.check:
        output=BytesIO()
        with ZipFile(output,"w") as z:
            for name,raw in data.items():
                entry=ZipInfo(name,(2026,12,20,0,0,0))
                z.writestr(entry,raw,compress_type=ZIP_DEFLATED)
        DEST.parent.mkdir(parents=True,exist_ok=True)
        DEST.write_bytes(output.getvalue())
    with ZipFile(DEST) as z:
        require(not z.testzip() and z.namelist()==list(data),"Unexpected archive members")
        for name,raw in data.items():
            require(z.read(name)==raw,"Stale reader copy of "+name)
    print(f"{DEST.name} verified. {len(data)} files. Geometry and both Mars runs passed.")


if __name__=="__main__":
    main()
