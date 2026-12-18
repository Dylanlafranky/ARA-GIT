"""Post-hoc check of enclosed probability equality, using exact polynomials."""
from fractions import Fraction as F
from math import exp, factorial, isclose
from functools import cache
from check import polynomial, write, label, survival, square


@cache
def tail(n, l):
    # t = 2r/n in a0. The survival probability is exp(-t)*T(t).
    # Integrate each polynomial term from t to infinity by parts.
    q = [0]+polynomial(n,l)
    w = square(q)
    weights = [factorial(i)*c for i,c in enumerate(w)]
    norm = sum(weights)
    T = [F(sum(weights[i:]),factorial(i)*norm) for i in range(len(w))]
    assert T[0] == 1
    return q, norm, T


def evaluate(p, t):
    total = F(0)
    for v in reversed(p):
        total = total*t+v
    return total


def cdf(n, l, r):
    t = 2*F(r)/n
    return 1-exp(-float(t))*float(evaluate(tail(n,l)[2],t))


def pair(n, l, j):
    u, nu, a = tail(n,l)
    v, nv, b = tail(n,j)
    # F_l-F_j is exp(-t) times (b-a). Check if it factors as a
    # constant times u*v. Infer the constant from one nonzero term.
    product = [0]*(2*n+1)
    for i,x in enumerate(u):
        for k,y in enumerate(v):
            product[i+k] += x*y
    diff = [y-x for x,y in zip(a,b,strict=True)]
    i = next(k for k,x in enumerate(product) if x)
    factor = diff[i]/product[i]
    match = all(d == factor*p for d,p in zip(diff,product,strict=True))
    if j == l+1:
        k2 = F(1,(l+1)**2)-F(1,n*n)
        assert match and factor>0 and factor**2*k2*nu*nv*F(n*n,4)==1
    return match


def main():
    for name,n,l in [('1s',1,0),('2s',2,0),('2p',2,1)]:
        for r in range(1,21):
            assert isclose(cdf(n,l,r),1-survival(name,r),abs_tol=2e-14)
    rows = []
    nodes = []
    for n in range(2,13):
        for l in range(n-1):
            for j in range(l+1,n):
                rows.append(dict(shell=n,first=label(n,l),second=label(n,j),
                                 adjacent=int(j==l+1),product_identity=int(pair(n,l,j))))
        # The next-to-highest l has only one positive radial node.
        r = n*(n-1)
        t = F(2*r,n)
        assert evaluate(tail(n,n-2)[0],t)==0
        orbitals = list(range(max(0,n-3),n))
        common = [evaluate(tail(n,l)[2],t) for l in orbitals]
        assert len(set(common))==1
        nodes.append(dict(shell=n,node_state=label(n,n-2),radius_a0=r,
                          equal_states=" ".join(label(n,l) for l in orbitals),
                          enclosed_probability=cdf(n,n-1,r),radius_over_harmonic=r/n**2))
    write("crossings.csv",rows)
    write("node_examples.csv",nodes)
    for adj in [1,0]:
        filtered = [row for row in rows if row["adjacent"]==adj]
        print("adjacent" if adj else "non-adjacent",
              sum(row["product_identity"] for row in filtered),"/",len(filtered))
    print(nodes[:3])
    assert isclose(cdf(2,0,2),1-7*exp(-2))
    assert isclose(cdf(3,1,6),1-2185/45*exp(-4),abs_tol=1e-12)


if __name__ == "__main__":
    main()
