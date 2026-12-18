# T489C · Can a quarter and a half locate a missing turn?

18 December 2026 · Dylan asked whether 0.25 and 0.50 helped. Terra used [T489B's direction around A](CURVE.md) and chose to match the same marks on both passes. This is an exploratory reanalysis of known dates. The earlier improvement from continuing the curve used neither mark.

**The two marks gave us a way to check the mirror symmetry of Procyon's passage.** They let us find the centre of the turn without a Hubble visit at the centre. Other matched marks also work. The parent and the axis have to be fixed before a landmark can play this role.

## What the marks locate

Use the Hubble positions of B relative to A and fit the apparent ellipse as in T489B. From that fit alone obtain the direction angle $\nu$ in the orbital plane relative to closest approach. The direction diameter is $x=1-\cos\nu$. Zero is closest approach by choice of axis. Keep the sign of the angle to tell the two passes apart.

The quarter mark is at ±41.41° and the half at ±60°. The Hubble-only fit for Sirius runs from +67.70° to +170.00°. It contains neither mark on this diameter. The reflected positions 1.50 and 1.75 occur once each. The corresponding Procyon sweep runs from −150.87° to +96.70°, so we can check both passes there.

For each angle, estimate its date by interpolating linearly in **signed angle** between the two Hubble visits on either side. This approximates a changing angular speed. The turn itself falls between October 2007 and February 2011. Interpolating directly in folded diameter across that gap would lose the reversal.

| Procyon, direction around A | Estimated Besselian year |
|---|---:|
| Inward through 0.50 | 2005.91881 |
| Inward through 0.25 | 2006.95421 |
| Outward through 0.25 | 2010.89452 |
| Outward through 0.50 | 2011.92894 |

The two estimated traversals took **378.18 days inward and 377.82 days outward**. Each matched pair estimates the centre as the average of its crossing times. The estimates differ by 0.18 day. The small difference is agreement between two calculations with shared observations. The four crossings are interpolated and 0.18 day is not a measurement uncertainty.

This symmetry follows for any matched angle on an ideal Kepler ellipse. Reversing the signed angle about closest approach reverses the time offset in [Kepler's equation](https://aa.quae.nl/en/reken/kepler.html). We used no published period to estimate the four crossing dates. We used the [published Procyon elements, Table 8](https://arxiv.org/pdf/1510.00485#page=63) for comparison only. The tabulated closest approach plus one period gives 1968.076 + 40.840 = 2008.916. Both inputs have quoted uncertainties of about eight days each and their covariance matters. The published fit includes the same [Hubble observations, Table 3](https://arxiv.org/pdf/1510.00485#page=56).

## How much depends on the choice?

| Mark | Centre minus published reference in days | Range after removing one interior visit and refitting, in days |
|---|---:|---:|
| 0.25 | +3.05 | −6.00 to +31.94 |
| 0.50 | +2.88 | −11.05 to +13.79 |
| 0.75 | +0.34 | −15.77 to +19.12 |
| 1.00 | +7.10 | −6.73 to +14.52 |

The ranges are sensitivity checks across 16 omissions. Direct interpolation at zero in signed angle gave +13.04 days. Interpolation at zero in the equal-area phase of the same fitted ellipse gave +0.93 day. Those two readings use the dates bracketing zero. The paired readings use additional dates. We cannot rank marks by physical significance from these discrepancies.

## What can the pair recover?

The estimated 0.25 and 0.50 midpoints rely on five distinct dates. I removed each timestamp in turn, retained its measured position and recovered the date by requiring the two midpoints to coincide. The mean absolute difference from the recorded epochs was **0.69 day**. A straight-line fit of time against the ellipse's equal-area phase using the same four available dates gave **0.86 day**. The five reconstructions rearrange one symmetry equation and share observations. They are one consistency check. All the dates were known before this follow-up.

The useful information is the relation between two passages at the same place on an oriented diameter. Neither the 0.25 step nor the 0.50 step alone assigns a fraction of time, energy or coupling. The results leave open whether ARA selects landmarks with distinctive physical behaviour.

[Five date reconstructions](landmark_results/date_checks.csv) · [Crossings and omissions](landmark_results/paired_crossings.csv) · [Code](landmarks.py)

To repeat with Python and NumPy, run the following command in this folder with a fresh output directory. The script verifies its position-only diameter against the saved T489B result. Days follow T489's 365.25-day convention.

~~~sh
python -B landmarks.py replay_c
~~~
