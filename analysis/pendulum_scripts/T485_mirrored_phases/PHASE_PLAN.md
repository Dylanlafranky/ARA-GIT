# T485 · The two halves of the angle wave

14 December 2026, Brisbane · Written before scoring the new comparisons. [Trigger plan](TRIGGER_PLAN.md) · [July description of the mirrors](../../../FableConvo/SESSION_RECORD_2026-07-24_H1_PUBLIC_HYDRAULICS.md#single-wave-ara-and-mirrored-te-ara-correction)

## The cut Dylan chose

Dylan selected **the trough of the angle wave**. Take three consecutive confirmed local extremes of the same arm in time order, high L → low C → high R. Each side is one half of this cycle. Mark L at 0, C at 1 and R at 2. Phase A falls from L to C. Phase B rises from C to R. Opposite sides of the trough at the same fraction of **their own** height and time ranges are the mirror comparison. Here a high is a local maximum of the signed angle. The middle trough can be either side of hanging. We do not replace it by a crossing of the downward vertical, a speed maximum or a clock midpoint.

Terra's test distinguishes whether the two sides have similar shapes, how long each lasts and whether other linked arms reverse at the same time. No fitted dynamics. My prediction is that the mirrored shape will beat a straight ramp, that the absolute lengths will match less well, and that mirroring all three arms together will be less reliable than mirroring the turning arm.

Use [T483's turn detector and angle convention](../T483_ridge_forecast/PLAN.md). Use the three free recordings, reporting run 1 separately because of its earlier training role, and one driven record separately. The comparison set is free runs 2 and 3. Retain all arms and keep the arm-1 result identifiable. Pool by event only within declared groups. Report incompletes. The records have been explored. This tests a new cut on existing data.

## 1 · Can we forecast the next high peak at the handover?

Wait until the angle has risen 0.02π above its running low, so the trough is actually known. At this issue k we know L, C and the preceding low P. Keep low triggers with all three points and the original 180-sample warmup. Predict

    mirror peak time = tC + (tC − tL)        mirror peak angle = angle at L
    previous-rise time = tC + (tL − tP)     last completed rising half
    previous-rise angle = angle at C + (angle at L − angle at P)

Compare also to the typical time and height of a rise measured in free run 1 for the same arm. Those typical values are descriptive in sample on run 1. Retain already expired calls as failures of live timing and in all error averages. Do not clip them to issue. Include only the next confirmed high as outcome. Check that it lies strictly after the issue and report exceptions. Absolute clock error in ms is the primary prediction score. Report absolute angle errors in degrees on the same events. Claim transferable timing here only if mirror beats both timing references in both free test runs on the pooled arms. Report the individual arms too. Provide descriptive paired 95% intervals for gains using circular blocks of eight consecutive cycles by arm and recording, 5,000 draws, seed 1485. The arms are coupled, so also show the per-run results and treat intervals as approximate.

The assigned phase and clock coordinates answer different questions. After R is observed compute where C fell on a uniform time ruler, x_clock = 2(tC − tL)/(tR − tL). Report the median, median absolute distance from 1 and share within 0.1 of 1 (within five percentage points of clock halfway). This band is descriptive. Do not use the completed time ruler as input.

## 2 · Is the waveform mirrored after accounting for scale?

With completed endpoints only, walk **outward from C** to L and R at 99 equally spaced interior fractions of their own durations. Linearly interpolate the measured angles in recorded time. On each side subtract the trough angle and divide by the height of that side's peak above the trough. Leave any inner wiggles or excursions intact. The predicted right profile is the left profile read outward from the trough. Compare it with a straight ramp s, the simple circular projection (1 − cos πs)/2, and the previous rise P to L scaled the same way. Score each cycle by mean absolute difference in units of right-hand rise, then average cycles equally. A basic shape result requires beating the ramp on each free test run. Evidence for information specific to this paired wave requires beating the circular projection and previous rise on both as well. This comparison uses the true right duration and height. It is strictly retrospective. Report an additional diagnostic keeping each side's native height and using equal durations only in the fraction coordinate.

## 3 · Does the mirror extend to the other relationships?

At the same confirmed trough k, predict the two T484 sphere points at k+80 samples. Reflect **the angles** about C in time, using samples 2C−(k+80) and 2C−(k+60) for the endpoint and trailing motion. Rebuild the sphere with the derivative in forward order. This rule deliberately tests whether the three arms mirror about the same instant. The nominal step is 1 ms. Use only available past samples, retain forecasts extending beyond L with a flag and give the subset staying inside the first wave separately. Compare with holding and the 20 → 80 ms arc at those very same issues. Also compare the turning arm's predicted angle and each other arm's predicted angle with holding in native degrees. No access to R or to future turns when forecasting. This local check is separate from peak timing.

## Additional physical reference

For clarity record the first crossing of the downward vertical between L and C where one exists. Report coverage and its delay to C. A separate, descriptive peak-to-vertical-to-opposite-extreme reading only uses swings that span the vertical. It cannot replace the chosen angle-wave centre. All analyses preserve the exclusions and the original [T484](../T484_spherical_wave/README.md) results.
