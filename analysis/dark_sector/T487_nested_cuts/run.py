"""Run T487 from any working directory, writing to a new results directory."""
import argparse
import hashlib
import platform
import numpy as np
from pathlib import Path
import scipy
import audit
import distances
from inputs import HERE
import nested
import posterior


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination',nargs='?',type=Path,default=HERE/'results')
    args=parser.parse_args()
    out=args.destination
    out.mkdir(parents=True,exist_ok=False)
    nested.reconstruct(out)
    audit.changes(out)
    audit.hubble(out)
    distances.run(out)
    posterior.run(out)
    plan=hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest()
    nested.write(out,'environment.csv',[dict(python=platform.python_version(),numpy=np.__version__,
                                               scipy=scipy.__version__,plan_sha256=plan)])
    print(out.resolve())


if __name__=='__main__':
    main()
