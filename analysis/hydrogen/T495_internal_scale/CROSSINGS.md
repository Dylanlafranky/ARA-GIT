# T495 follow-up · Equal contents at a radial node

18 December 2026 · [Main report](README.md) · Exploratory calculation after the initial results. This is a consequence of the ideal hydrogen equations. No claim of priority or laboratory confirmation of these radii.

Draw an imaginary sphere of radius $r$ around the proton. In each of two separate states calculate the probability $F(r)$ of finding the electron anywhere inside it. Compare **everything inside** with the **density at the surface**. A radial node is a positive radius at which the wavefunction vanishes in every direction.

## The smallest example

In Bohr units, direct integration gives

$$
F_{2s}(r)-F_{2p}(r)=e^{-r}r^3(2-r)/12 .
$$

The 2s state puts more probability inside every positive radius below 2. The 2p state puts more inside every finite radius above 2. At 2 they each enclose 5.2653%. One radial density vanishes there and the other does not. There is no moving sharp edge, and the two states need not be populated simultaneously.

On an ARA cut $x=2F_{2p}/(F_{2s}+F_{2p})$, this gives a crossing of 1 at the 2s node. At the origin both inputs vanish. At infinity both tend to one, so the ratio also tends to 1. The finite crossing is more informative than the common endpoint. If instead one measures inside versus outside a *single* state, its ridge is at its median radius. Those are 5.799 and 4.671, respectively. **The same node does not mark half of either cloud.**

## Why it repeats

Fix the shell $n$ and take neighbouring orbital labels $\ell,\ell+1$. Let $u=rR_{n\ell}$ and $v=rR_{n,\ell+1}$ be real reduced radial functions normalized to unit integral of their squares. Choose each positive near zero. Define

$$
W=\frac1{\ell+1}-\frac{\ell+1}{r},\qquad
k=\sqrt{\frac1{(\ell+1)^2}-\frac1{n^2}}.
$$

In atomic units the reduced Coulomb equation gives
$(-d/dr+W)(d/dr+W)u=k^2u$. Reversing the factors raises $\ell$ by one at fixed $n$. Normalization and the stated signs give $(d/dr+W)u=-kv$ and $(-d/dr+W)v=-ku$. This is the standard [radial factorization](https://web.mit.edu/~csuggs/www/806-2014.pdf#page=165), also discussed in [Suzuki's ladder operator notes](https://bingweb.binghamton.edu/~suzuki/QM_Graduate/Hydrogen_atom_III-operator_method.pdf).

Multiply out the derivative of the product. The two terms containing $W$ cancel.

$$
(uv)'=k(u^2-v^2),\qquad
F_{n\ell}(r)-F_{n,\ell+1}(r)=\frac{u(r)v(r)}{k}.
$$

Both reduced functions vanish at zero, which fixes the integration constant. Thus a positive radial node of either state gives equal enclosed probability. The two reduced functions cannot vanish together at a positive radius because the first-order equations would then give the identically zero solution. At a node the derivative of the probability difference is therefore nonzero. These are genuine crossings.

**Three at once.** For an orbital with two neighbours in the same shell, each of its radial nodes supplies an equality with each neighbour. The 3p node is at 6 Bohr radii. The 3s, 3p and 3d states therefore enclose exactly the same fraction there. Their mean radii are 13.5, 12.5 and 10.5 Bohr radii. The common fraction is about 11.0674%.

The state $\ell=n-2$ has one positive radial node at $r=n(n-1)$ in Bohr units, since its degree-one Laguerre factor is $2(n-1)-2r/n$. This gives the [sequence of examples](node_examples.csv) at 2, 6, 12, 20 and onward. Relative to the harmonic length $n^2$, the fraction is $(n-1)/n$. The half in shell two does not stay fixed.

## Checks and limits

[Exact polynomial check](crossings.py) · [All 286 pairs](crossings.csv) · [Numerical integration](verify.py)

For $t=2r/n$ the probability outside a sphere is an exponential times a polynomial, obtained by integrating the squared reduced wavefunction term by term. I subtracted those polynomials and tested exact proportionality to the reduced-function product. All 66 adjacent pairs through shell 12 satisfied the identity including its normalization. None of the 220 non-adjacent pairs satisfied this *product identity*. Non-adjacent states can still have individual crossings, as the 3s and 3d example demonstrates. The numerical checks integrate each of the example states independently.

The relation concerns probability enclosed by a mathematical sphere in the nonrelativistic Coulomb model. It does not describe a measured transfer through a node, a time of excitation, a new force or the origin of spacetime. The ARA contribution here is a way to ask which two readings share a ridge while retaining different internal shapes. Predicting the radius from a separate geometric rule would be another test.
