"""Terra's read-only audit of selected archived ARA dark-sector calculations.

Python 3.10+ with standard library. Read literal inputs, never import the old analyses.
The external comparisons transcribe posterior central values from two published tables.
They are conditional on the papers' base flat LCDM fits, not a fit of a new model.
"""
from pathlib import Path
from math import isclose, log, pi, sqrt
from statistics import mean, median, linear_regression
import ast

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "archive" / "numbered_tests"
PHI = (1 + sqrt(5))/2


def literal(path, name):
    tree = ast.parse(path.read_text(encoding="utf-8-sig"))
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(v, ast.Name) and v.id == name for v in n.targets):
            return ast.literal_eval(n.value)
    raise KeyError(name)


def source(prefix):
    return next(OLD.glob(str(prefix)+"_*.py"))


def triple(prefix):
    return tuple(literal(source(prefix), key) for key in ("Omega_de", "Omega_dm", "Omega_b"))


def spearman(x, y):
    n = len(x)
    assert n == len(y) == len(set(x)) == len(set(y))
    d2 = sum((sorted(x).index(a)-sorted(y).index(b))**2 for a,b in zip(x,y))
    return 1 - 6*d2/(n*(n*n-1))


def archival_tables():
    path = source(118)
    data = literal(path, "galaxy_types")
    residuals = [c - 10**(.905-.101*(m-12)) for _,m,c,*_ in data]
    rho = spearman([v[-1] for v in data], residuals)
    env = spearman(literal(path, "env_scores"), literal(path, "env_ratios"))
    print("118 category correlations (8 types, 5 environments)", rho, env)
    print("118 literal test4", literal(path, "test4"), "test3 input labelled best", literal(path, "sigma_dm_best"))
    print("118 void SFR assumed fraction", 10**literal(path, "sfr_enhancement")-1)
    dwarfs = literal(source(119), "dwarfs")
    for state in (True, False):
        group = [v for v in dwarfs if v[4] == v[5] == state]
        print("119 active", state, "n", len(group), "mean slope", mean(v[3] for v in group))
    curve = literal(ROOT/"Mapping"/"galactic_rotation_phi_test.py", "ROTATION_CURVE")
    x = [log(v["R_kpc"]) for v in curve]
    y = [log(v["Vc_km_s"]) for v in curve]
    beta = linear_regression(x,y).slope
    local = []
    for i in range(len(x)):
        a, b = max(i-1,0), min(i+1,len(x)-1)
        slope = (y[b]-y[a])/(x[b]-x[a])
        local.append(sqrt(2*(1+slope)))
    print("MW global, median kappa/Omega", sqrt(2*(1+beta)), median(local),
          "within 0.10 of phi", sum(abs(v-PHI) <= .10 for v in local), "of", len(x))


def budget(alpha):
    dm = 1/(PHI**2+1+PHI**(-alpha))
    return PHI**2*dm, dm, dm/PHI**alpha


def report(label, predicted, reference):
    diffs = [abs(x-y) for x,y in zip(predicted, reference)]
    rel = [100*d/o for d,o in zip(diffs, reference)]
    print(label, "fractions DE,DM,b", predicted)
    print("  absolute gaps in percentage points", [round(100*x,6) for x in diffs])
    print("  relative gaps (%)", [round(x,6) for x in rel], "mean", mean(rel))


def legacy():
    b = 1-3/pi
    dm = (1-b)/(1+PHI**2)
    report("119", (PHI**2*dm, dm, b), triple(119))
    s8 = literal(source(120), "sigma8_planck")
    print("120 and 121 sigma8 candidates", pi/(2*PHI**2), PHI/2, "vs", s8)
    target = triple("243BL8")
    assert target == triple("243BL4") == triple("243BL6")
    print("BL4 implied exponent from rounded DM/b", log(target[1]/target[2], PHI))
    def error(alpha):
        return 100*mean(abs(v/u-1) for v,u in zip(budget(alpha),target))
    scan = (0.5 + 4.5*i/9999 for i in range(10000))
    best = min(scan, key=error)
    print("BL6 optimum exponent and mean relative gap (%)", best, error(best))
    report("BL8", budget(3.5), target)
    assert isclose(sum(budget(3.5)), 1) and round(error(3.5), 2) == .77


def sky():
    # (omega_c, sigma_c, omega_b, sigma_b) with omega_i = Omega_i h^2.
    # Table 2, https://arxiv.org/pdf/1807.06209#page=16
    # Table 5, https://arxiv.org/pdf/2503.14452#page=31 (last three in this list)
    sources = {
        "Planck TT,TE,EE+lowE+lensing": (.1200,.0012,.02237,.00015),
        "ACT": (.1238,.0021,.02259,.00017),
        "P-ACT": (.1193,.0012,.02250,.00011),
        "P-ACT-LB2": (.1174,.0006,.02258,.00010),
    }
    r = PHI**3.5
    print("Fixed cold dark matter / baryons", r)
    for name,(c,sc,b,sb) in sources.items():
        # For any covariance, sd(c-r b) <= sd(c)+r sd(b).
        # +/- values taken as SDs here. This is not a likelihood or a p-value.
        print(name, "central ratio", c/b, "model relative gap (%)", 100*(r*b/c-1),
              "linear contrast", c-r*b, "max SD", sc+r*sb,
              "absolute contrast / max SD", abs(c-r*b)/(sc+r*sb))
    print("P-ACT-LB2 using all non-baryonic matter instead", (.3003-.04821)/.04821)


def landmarks():
    de, dm, b = budget(3.5)
    # T122 assumes constant vacuum density and pressureless matter, no transfer.
    # T243BL uses the late-time matter + Lambda acceleration condition.
    z_phi = 1/PHI
    def ratio(z):
        return de/(dm*(1+z)**3)
    def z_acc(alpha):
        return (2*PHI**2/(1+PHI**(-alpha)))**(1/3)-1
    a_phi = 1/(1+z_phi)
    assert isclose(ratio(z_phi), a_phi) and isclose(a_phi, z_phi)
    assert isclose(z_acc(3), z_phi) and not isclose(z_acc(3.5), z_phi)
    print("At the inverse-phi cut, a (today=1), z, DE/DM", a_phi, z_phi, ratio(z_phi))
    print("DE/DM at z=0, z=1/phi, z=1", ratio(0), ratio(z_phi), ratio(1))
    print("z for equal DE & DM, equal DE & all matter, acceleration transition",
          (de/dm)**(1/3)-1, (de/(dm+b))**(1/3)-1, z_acc(3.5))
    print("July x_V/G at z=1/phi", 4*de/(2*de+(dm+b)*(1+z_phi)**3))
    print("DM/b implied by acceleration exactly at 1/phi", PHI**3)
    print("Formal invariant (1+z)^3 times DE/DM at z=1", 8*ratio(1))


if __name__ == "__main__":
    archival_tables()
    legacy()
    sky()
    landmarks()
