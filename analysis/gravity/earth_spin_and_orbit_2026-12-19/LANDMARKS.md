# Can the quarter and half recover the difference from 2°?

19 December 2026 · Exploratory calculation for Dylan La Franchi with Ai companions · [Moving parent](MOVING_PARENT.md) · [Script](landmarks.py) · [Summary](landmarks.json) · [All crossings grouped by orbit](landmark_cycles.csv)

**Dylan’s hypothesis.** The ideal relationship is 2° per Earth spin. He reads the departure as distortion and suggested measuring it through 0.5 and 0.25. I used the earlier orbital interpretation of those marks and extended it to four arcs. The reference here is the sum of the travel of both ends of the proposed moving boundary. Earth's own direction around the Sun advances about 0.983° per spin.

**Result.** The four intervals alone put the spin count above the exact 2° reference in all 26 orbits. Their mean estimate of the excess was 0.632 spin. Adding the Sun–Earth distances at the eight boundaries and an elliptical orbit model gave 0.662 spin. The full return gave 0.661 spin. Changing the centre to include the Moon greatly improved the time estimate with the ellipse model, while the mean excess remained.

## Which 0.5 and 0.25?

In the [hierarchy](<../../../6.1 Terra/ARA_CONNECTION_SCALE_RESEARCH.md#finding-the-grandchild-core-from-the-parent>), the Sun has its centre at 1. The next two centres on the chosen branch are 1.5 and 1.75. Reflected across 1 they are 0.5 and 0.25. These positions are distinct from [shares of a common amount](<../../../6.1 Terra/ARA_RUNG_POSITION_AND_PARTICIPATION_2026-12-18.md>) or the [Moon/Sun tidal ratio](../earth_moon_sun_2026-12-17/README.md). None of those numbers alone supplies a clock.

The [T489C orbital method](../T489_visual_binary_participation/LANDMARKS.md) reads a projected diameter as x = 1 − cos θ. I kept that ruler, using the Earth direction from the Sun on 1 January 2000 at 00:00 TDB as the fixed start, measured in the J2000 ecliptic plane. The earlier binary example used the direction of closest approach. This choice keeps the axis fixed without using a future turning date. One spin means 86,164.09054 seconds throughout.

| Passage | Orbital angles | Spins in the example starting 1 Jan 2024 |
|---|---:|---:|
| 0.25 → 0.50 | 41.410° → 60° | 18.48932 |
| 1.50 → 1.75 | 120° → 138.590° | 19.27688 |
| 1.75 → 1.50 | 221.410° → 240° | 19.34111 |
| 0.50 → 0.25 | 300° → 318.590° | 18.54310 |

The example restarts the ruler on 1 January 2024, as in the earlier display. It overlaps the main record and is excluded from the 26 scores. All four spans cover the same angle. Two take longer than the other two. Together they cover **74.3615°**, or **20.656%** of the circle.

### Recover the whole from four timed pieces

1. **Timing alone.** Add just the four elapsed times. Divide by the fraction of the circle covered. For the 2024 example the estimate is 366.23985 spins. Counting all the way to the starting direction gives 366.25552. The estimate is 22.5 minutes short. A faster arc and the slower arc opposite it tend to compensate.
2. **Timing and eight distances.** Use only those four durations and the eight projected distances to the Sun at the marks. Estimate how much area the four arcs cover in a fitted ellipse. Divide their time by that area fraction. This introduces [Kepler’s equal-area law](https://science.nasa.gov/solar-system/orbits-and-keplers-laws/). The 2024 estimate is 366.26941 spins, 20.0 minutes long.
3. **Whole path comparison.** As a check, use the [earlier T489A area calculation](../T489_visual_binary_participation/README.md) with positions around the entire orbit at 1° intervals plus the endpoints. Its area weights are the mean of the two squared radii times the angular step. This comparison requires more of the path.

The first two estimates omit the time gaps between the four arcs and the date of return. Both need a spin clock to convert observed durations to a spin count. They reconstruct an orbital period from a partial record. The 2° boundary period and the physical origin of Earth's spin are separate questions.

## How much of the gap was recovered?

Use d = 1 au and r = Earth's equatorial radius. Let N be Earth spins per orbital return. The earlier circular rolling calculation gives a combined boundary reading B = 720(d/N + r)/(d + r) degrees per spin. Setting B = 2 yields N₀ = 360d/(d − 359r) = **365.595824** spins. Thus N − N₀ measures excess spins and 2 − B measures the corresponding angular shortfall.

| Earth, 26 orbits | Mean spins | Excess over N₀ | Mean angular shortfall | Mean absolute error per orbit |
|---|---:|---:|---:|---:|
| Four durations | 366.227717 | +0.631893 | 0.003398° | 41.20 min |
| Four durations and eight distances, ellipse | 366.257344 | +0.661520 | 0.003557° | 23.66 min |
| Four durations and whole-path area | 366.257406 | +0.661581 | 0.003557° | 27.67 min |
| Direct orbital returns | 366.256407 | +0.660583 | 0.003552° | reference |

The timing-only estimate recovers 95.7% of the **mean excess above the chosen reference**. That percentage is a ratio of averages. The minute errors measure individual performance. Under the stronger assumption that the two ends travel exactly 2° per spin at every instant, allowing the measured distance d to vary gives an average prediction of 365.597420 spins. This uses the integral of d/(d − 359r) per degree around the orbit. It still leaves 0.658987 spin. Changing the radius alone explains little of the mean difference.

## What changed when the Moon was included?

Replace the centre of Earth with the Earth–Moon centre of mass. Take the Earth position and add the geocentric Moon vector multiplied by the Moon's fraction of their combined mass, using [JPL gravitational parameters](https://ssd.jpl.nasa.gov/astro_par.html). I checked 1,900 shared dates against the separately saved [T317 barycentre](../../phi_calibration/data/t317/emb_vectors.csv) minus the [Sun](../../phi_calibration/data/t317/sun_vectors.csv). They agree within a millimetre. Both archives use the same underlying DE441 model.

The combined centre had already passed the initial reference direction at the first timestamp. Compare the same 25 complete cycles in both frames. The B formula remains an Earth-scale benchmark when we change the tracked point. No physical radius has been assigned to the pair.

| Mean absolute error | Follow Earth | Follow Earth–Moon centre |
|---|---:|---:|
| Four durations | 42.59 min | 42.38 min |
| Four durations and eight distances, ellipse | 23.16 min | **1.90 min** |
| Four durations and whole-path area | 27.04 min | **0.41 min** |

The mean measured return changed by only **0.033 minute** between the two choices of centre. Individual returns shifted by 2.85 minutes on average in absolute value. The Earth–Moon centre follows a path much closer to a two-body ellipse. This is evidence that the choice of centre matters for reconstructing the timing. The mean discrepancy against 2° survives. The comparison does not isolate every lunar influence or identify what produces the remaining gap.

## Are the specific marks essential?

I kept four windows of exactly the same width and shifted their centres symmetrically. The ARA windows are centred at approximately 50.705°, 129.295°, 230.705° and 309.295°. These checks followed inspection of the main result.

| First centre, with three reflections | Earth timing only, 26 cycles | Earth plus eight radii, 26 cycles | Earth–Moon centre plus eight radii, 25 cycles |
|---|---:|---:|---:|
| 50.705° from the ARA marks | 41.20 min | 23.66 min | 1.90 min |
| 45° | 37.59 min | 37.59 min | 0.44 min |
| 30° | 105.34 min | 34.09 min | 3.75 min |

The ARA marks work well and give the smallest Earth error in the eight-distance comparison. The 45° placement does better in the other two columns. Symmetry and the changing orbital speed both matter. The result supports recovering a period and estimating the departure from the chosen ideal. It leaves open the uniqueness of the marks, the existence of an independently rotating solar boundary, and the cause of the departure.

## Calculation details

The [first check](README.md#check-against-the-recorded-trajectory) describes the 9,498 daily T308 records from 2000 to 2026. Interpolate positions and velocities as before and locate each signed-angle crossing by bisection. The orbital return is a 360° advance in the reference plane. A seasonal slice, a repeat of a direction and a full three-body recurrence are different events. The records and the full-period answer were already known. These are retrospective checks using related cycles from a single ephemeris.

For the eight distances, assume a planar ellipse with the Sun at a focus. Write the radius as p/(1 + k), with k = eₓ cos θ + eᵧ sin θ. The radius at the opposite angle is p/(1 − k). Their difference (opposite minus current) divided by their sum recovers k. Reflect θ to 180° − θ to separate the two components. Average the component estimates from the two landmark angles. Convert the four arcs to fractions of the ellipse by differences of mean anomaly, using M = E − e sin E, where E is eccentric anomaly in radians. The circular and known-ellipse checks compare this procedure with uniform motion and numerical area integration. The ellipse is additional physical modelling supplied by Ai companions.

Run `python -B landmarks.py` here with Python 3.10 or later. It checks the input alignment, circular limit, numerical ellipse integral, T317 reference and 2024 return, then prints the summary. Use `--write` to refresh the JSON and CSV. Timing errors use 60-second minutes. The CSV entries for the separate 2024 example are tagged Jan2024.
