# What opens when water freezes?

16 December 2026 · [Connection and cooling](ARA_WHAT_A_CONNECTION_KEEPS_2026-12-16.md) · [Reproduce the calculation](verify_ice_volume_2026_12_16.py)

Dylan asked whether expansion on freezing means settling into a larger sphere, or whether maintaining the relative positions of neighbours requires additional information. I take the observation to be an increase in volume for a fixed mass of water that can expand freely at ordinary atmospheric pressure. Other liquids and other ice phases can behave differently.

## How a local constraint can enlarge the whole

In ordinary ice, the four nearest oxygen neighbours of each interior oxygen sit approximately at the corners of a tetrahedron. The directions and spacing repeat across a crystal grain. Maintaining those directions leaves gaps. The liquid can rearrange and use more of that space. [Schulson's description and figure 1](https://www.tms.org/pubs/journals/JOM/9902/Schulson-9902.html) give the open lattice, the near-melting distances and the stacking arrangement.

In the language of the question, a persistent local relationship can generate a larger pattern. This leaves fewer ways for the neighbours to move relative to one another. Knowing the crystal's orientation and one oxygen site helps locate many others. The oxygen pattern still allows multiple arrangements of the hydrogens, as described by [Caltech](https://www.its.caltech.edu/~atomic/snowcrystals/ice/ice.htm). The [thermodynamic entropy of the water falls on freezing](https://courses.physics.illinois.edu/phys213/sp2014/lectures/lecture20.pdf#page=18). Greater predictability of the relative positions is compatible with this. There is no separate requirement here for information to occupy extra physical volume.

## What was already in the project?

I checked Git commit `32fba8c` dated 22 April 2026. Its `115_water_rosetta_stone.py` and the current archived file have the same blob ID, `a9b6954dc08bcd990cb953b0c5921993c50fbb6e`. The script supplies [a generic hydrogen-bond oxygen spacing of 2.75 Å](../archive/numbered_tests/115_water_rosetta_stone.py#L424) and [four neighbours in ideal ice](../archive/numbered_tests/115_water_rosetta_stone.py#L453). These are known physical inputs. The [July mapping](../FableConvo/ARA_MAPPING_WATER.md#L13) also describes the network. [Script 116b](../archive/numbered_tests/116b_circle_packing_gap.py#L4) concerns perimeters on an atomic sphere. Its percentage has no direct volume interpretation here.

I supplied the additional assumption of a regular hexagonal ice Ih network. The shape and stacking of the lattice are necessary inputs. Four neighbours alone do not specify them. I knew the observed expansion before this calculation.

## From one distance to volume

For a regular tetrahedral arrangement with nearest oxygen separation d, the angle between neighbouring directions has cosine −1/3. Thus the side between two neighbours is a = √(8/3) d. In the ideal hexagonal stacking, one pair of layers advances d + d/3 along the vertical axis. Two such repeats give c = 8d/3. A [primitive hexagonal cell contains four water molecules](https://indico.bnl.gov/event/1743/contributions/3239/attachments/2768/3303/NNL-TSLs.pdf#page=18).

    Volume per molecule = (√3/2) a² c / 4 = 8 d³ / (3√3)
    Density = mass of one molecule / volume per molecule
    Expansion for equal mass = 100 × (liquid density / ice density − 1) %

I used [NIST's molecular weight](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1) of 18.0153, the SI Avogadro constant and [NIST's densities at 0 °C](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=926353). Liquid density 0.99984 g/cm³ sets the starting volume of 29.920 Å³ per molecule. I used the published ice density only for the comparison. The two alternate geometry inputs below are from Schulson, figure 1.

| Ice input | Volume per molecule, Å³ | Density, g/cm³ | Expansion |
|---|---:|---:|---:|
| April d = 2.75 Å with ideal stacking | 32.019 | 0.93430 | 7.02% |
| Published near-melting d ≈ 2.76 Å with ideal stacking | 32.369 | 0.92418 | 8.19% |
| Measured cell a = 4.523 Å and c = 7.367 Å | 32.630 | 0.91680 | 9.06% |
| NIST ice density reference | 32.633 | 0.91670 | 9.07% |

The unchanged April spacing gives the right direction and misses the expansion by 2.05 percentage points. The cubic dependence on distance makes the estimate sensitive to rounding. The measured cell calculation bypasses both the rounded single spacing and the ideal angles. It checks that the lattice accounts for the volume. It cannot be counted as an independent ARA prediction.

## What the two interpretations would have to explain

- **Larger extent.** If we represent each equal mass by a sphere of equivalent volume, the measured change is about 2.94% in radius. This is a conversion of the density measurement. A larger region of repeating order is a different observation. It may be a single grain inside an irregular piece of ice.
- **Relative information.** If the claim means that one molecule's position tells us more about its neighbours, we could measure how accurately nearer neighbours predict the next group of oxygen positions. The strongest comparison would keep those later positions hidden while making the prediction.
- **Which connections form.** In [high-pressure ice VI](https://journals.iucr.org/m/issues/2022/05/00/lt5051/index.html) each molecule again has four hydrogen-bonded neighbours. Two separate networks interpenetrate. That gives us a known example where the same local count admits a very different use of space. Pressure is different too. A future ARA account would need a rule for which arrangement forms under which conditions.

I left [July M2](../FableConvo/PROVENANCE_LEDGER.md#L702) unchanged. Today's question is compatible with an open, ordered network. It does not establish the full meaning of the older exchange.
