# T483 · Can the linked arms forecast displacement of a speed peak?

14 December 2026, Brisbane · Local analysis plan, before the new scoring. The laboratory records and the older T356 results have already been seen. The new rule is a development test on reused records.

## Observation card

- **Who** — Arm 1 of the [Kaheman et al. triple pendulum](https://github.com/dynamicslab/MultiArm-Pendulum) and the connected arms 2 and 3 in the same trace. Use free runs 1, 2, 3 and the driven triple. The local driven file lacks the cart channels. No outside cart series will be substituted.
- **What** — When will arm 1 move fastest in its next complete half-swing? Estimate both the signed displacement from the halfway time as a fraction of that half-swing and the delay in seconds from issuing the forecast. The largest magnitude of the recorded arm-1 angular velocity in the open interval supplies the time. This is a movement measurement. It does not measure the whole spring’s stored energy or the creation of a connection.
- **When** — At confirmation of a turn, forecast the full interval between the **next two** turns. This leaves the outcome in the future. Use only past and current angles for each prediction. Fit only on run 1, score both other free runs separately and together, and show the driven regime separately with the same fit.
- **Where** — The observed half-swing is a temporal parent in the T356 sense. Arm 2 is directly linked to arm 1. Arm 3 is one joint farther away. These are positions on a mechanical chain. Calling arm 3 a literal grandchild would require a further assumption.
- **Why** — Dylan's suggestion is that measuring additional coupled identities could explain some of the displacement left by a simple cut. We ask whether each additional relationship improves prediction and whether its relative participation contributes beyond phase alone.
- **How** — Compare the same fitting rule and history windows. Keep a timing reference, self-only, one relation, both relations, relative direction without activity shares, and conventional signal products. Do not choose the cut or preferred model from test errors.

## Timing

Keep every tenth sample as in [T356](../T356_PLAIN_ARA_PHYSICAL_PARENT_RIDGE_PROTOCOL_v1_FROZEN.md). Use recorded timestamps. Metadata checks found one duplicated raw timestamp with identical readings in free run 2 and one in the driven file. Decimation leaves one 0.9 ms step in each. Use nominal 1 ms sample indices only for feature lags. Arm position is wrapped relative to π, the hanging orientation in the previous work, confirmed on run 1. Check for branch jumps. Do not learn a reference from later samples.

The primary turn detector follows the running extreme and confirms reversal on a retreat of 0.02π radians, the earlier T356 prominence scale. Alternate seeking a high and a low. The first turn is for initialisation. No spacing filter, full-record peak ranking or future prominence is used for issuing a forecast. Use all origins after 180 ms with a preceding completed half-swing. For the clock comparison use the span of the last two already confirmed extrema as the duration and forecast the next full half-swing’s midpoint at 1.5 such durations from the last extreme, minus time elapsed to issue, floored at zero. Report censored end origins. A complete target has a strictly later speed peak between the next two extrema and at least five interior samples.

For a second, separately labelled comparison reuse the original arm-1 T356 intervals. For each eligible pair, take the estimate computed **50 samples before** its left endpoint. Compute the same rule on every possible sample from 180 ms onwards before selecting the archived test intervals. Fit a separate copy on run 1 in the same way. Score all eligible arm-1 intervals, and split by the previous definition of extra prominent internal turns, without spacing. These issue times are selected retrospectively, so this comparison is not an online alarm. T356's original target and verdict stand.

## Geometric reading and models

At each of lags 0, 80 and 160 samples define a two-coordinate point for each arm. Let u be its signed angle from hanging divided by π, so x = 1 + u on the earlier diameter. Let v be the 20-sample trailing angular change divided by π, elapsed seconds and a reference angular rate 2π/1.333 s from T356. Use p = u²+v² as a dimensionless activity measure. The declared axis scale is common to all arms. No conversion into joules is claimed.

Self uses p₁, u₁²−v₁² and 2u₁v₁. For successive arms i,j with S=pᵢ+pⱼ, append

    (pⱼ−pᵢ,  2(uᵢuⱼ+vᵢvⱼ),  2(uᵢvⱼ−vᵢuⱼ)) / S

These are signed imbalance, alignment and directed relative motion. Their squared sum is one for S>0. The imbalance is a centred ARA share 2pⱼ/S−1. The last two coordinates shrink when one participant contributes very little. This is Terra's way of combining Dylan’s geometry with movement. The sphere is a mathematical identity in this representation. The predictive question concerns future speed, which is outside that identity.

Use self, self + link 1–2, then self + both links. Compare both links with (a) the same relative angles at unit weight, using dot and determinant divided by √(pᵢpⱼ), and (b) the three unnormalised numerators on each link, preserving total scale. Set undefined ratios to zero. All models include the same self features. Fit a linear ridge regression to the two targets separately using training means and population standard deviations, centred outcomes, unpenalised intercept and penalty 5 added to the unnormalised cross-product diagonal. Clip forecast phase to [0,1] and delay below at zero. The peak phase is measured from 0 to 1 in time, with 0.5 the centre. The phase benchmark is always 0.5, and the delay benchmarks are the training median and, on online origins, the last-swing clock. Neither forecast uses the future interval length. T356 phase and clock time are distinct targets.

## Decision rule

Primary score is mean absolute phase error over free runs 2 and 3 combined. Ask for lower error at each addition of a neighbour, with the full rule beating self alone and midpoint by at least 5% each overall and beating self on both runs. Evaluate a benefit of participation only if both-links beats phase alone on each run. Claim a gain from normalisation only if it beats unnormalised products on each run. Separately ask if the full delay forecast beats self and both clocks overall and self on each run. Also show median absolute errors, signed early/late accuracy ignoring exact target ties, sample counts, and paired uncertainty for phase gains via resampling circular blocks of eight consecutive events separately within each run (5,000 draws, seed 483). These intervals are descriptive with only two test recordings. Driven and T356 comparisons cannot rescue a primary failure. No independent discovery or general law will be inferred.
