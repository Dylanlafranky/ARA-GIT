# T431 — Full-identity meristem generator

**Status:** frozen before the 10 h outcome image is opened or scored  
**Date frozen:** 2026-08-25 (Australia/Brisbane)  
**Framework role:** ARA-first whole-identity test; established phyllotaxis is a side-by-side crosswalk  
**Claim class:** preliminary empirical test on one raw, three-frame living meristem sequence

## The exact test in plain language

**Who:** one living Arabidopsis shoot-apical meristem is the parent identity. Independently detected auxin peaks are its ordered child identities.

**What:** test whether one fixed asymmetric child-to-child angular recurrence, combined with the radial movement learned from the parent at 0 and 5 hours, predicts the complete two-dimensional child pattern at 10 hours.

**When:** 0 h and 5 h are development frames. The 10 h frame is an untouched temporal holdout until this protocol and its hash exist.

**Where:** the parent is the observed meristem boundary. Child position is measured in polar coordinates around the independently observed CLV3 centre, then returned to Cartesian position for scoring.

**Why:** T302/T325/T326 mostly flattened the identity into angular sequences. T431 asks the stronger ARA question: does the asymmetric child sequence preserve the whole circular parent when radius and time are restored?

**How:** detect the parent and nine child peaks without any golden-angle or candidate-angle prior; fit radial motion and parent phase on 0→5 h; generate the 10 h pattern under each frozen candidate; compare it with the independently detected 10 h child set.

## Source and contamination boundary

Primary source: Galvan-Ampudia et al. (2020), public qDII–CLV3–DR5 Arabidopsis meristem sequence SAM7 at 0, 5 and 10 hours.

The paper's published primordium-ranking procedure explicitly contains a 137.5° angular score. Those published rank labels are therefore **not eligible** as independent evidence for Phi in T431. T431 uses raw microscopy channels and a Phi-blind peak detector. Published labels may be used only after scoring as a descriptive crosswalk.

## ARA identity declaration

- **Parent identity:** the entire observed meristem at one time slice.
- **Parent centre:** robust weighted centroid of the strongest 10% of CLV3 signal after projection and background correction.
- **Parent boundary:** the largest centre-connected tissue region in the reference/nuclear channel; its equivalent radius normalizes distance.
- **Children:** the nine most prominent, spatially separated local maxima of the auxin-facing field inside the frozen parent annulus.
- **Child order:** radial order only. No candidate angle is allowed in detection, ordering or matching.
- **Time direction:** 0 h → 5 h → 10 h.
- **ARA coordinates:** angular position is the around-parent traversal coordinate; normalized radius is the centre-to-boundary connection/development coordinate. The final test is made in the joint two-dimensional identity, not on either coordinate alone.

## Phi-blind reconstruction

### Image construction

1. Read the four-channel TIF using metadata where available; expected biological channels are DIIV, DR5, TagBFP and CLV3.
2. Form a surface-facing two-dimensional image by taking a robust upper-envelope projection through z (95th percentile, not a single maximum).
3. Background-correct each channel by subtracting its 10th percentile and divide by its 90th–10th percentile range.
4. Register 5 h to 0 h and 10 h to 5 h using translation and rotation that maximize normalized cross-correlation in the reference/nuclear channel. No angular recurrence is used.
5. Form the auxin-facing field as the sign-corrected DIIV channel. The sign is fixed from the reporter definition (higher auxin corresponds to lower DII); DR5 is retained only as a post-result crosscheck.

### Parent and child detector

1. Parent centre: CLV3-weighted centroid of pixels above the CLV3 90th percentile.
2. Parent radius: equivalent radius of the centre-connected reference mask, with the mask threshold fixed by Otsu's rule.
3. Smooth the auxin-facing field with Gaussian sigma equal to 0.025 parent radii.
4. Search the annulus 0.18–0.92 parent radii.
5. Select the nine highest-prominence local maxima subject to non-maximum separation of 0.08 parent radii.
6. If fewer than nine maxima exist, lower only the prominence floor in deterministic rank order; do not change the annulus, smoothing, separation or child count.

The detector is calibrated only on 0 h and 5 h. Once frozen, it is applied unchanged to 10 h.

## Generator fitted without the 10 h outcome

For each candidate angular increment \(\delta\):

1. Sort the nine detected children at 0 h and 5 h by normalized radius.
2. Fit a single phase offset and handedness at each development frame to minimize circular angular residuals. Only the phase offset and handedness are fitted; \(\delta\) remains fixed.
3. Extrapolate parent phase from 0→5 h linearly to 10 h.
4. Extrapolate each radial-order trajectory from 0→5 h linearly to 10 h, with radii expressed as a fraction of that frame's independently observed parent radius.
5. Generate nine 10 h Cartesian child locations from the predicted phase, frozen \(\delta\), and predicted radial order.
6. Match predicted to observed 10 h children by minimum-total-distance Hungarian assignment. Matching uses Cartesian distance only and cannot change the generated pattern.

## Frozen candidate family

- **Exact Phi/golden angle:** \(\delta = 2\pi/\phi^2 = 137.507764°\).
- **3/8 connection-form control:** \(135°\).
- **Fibonacci rational approximation:** \(8/21\) turn = \(137.142857°\).
- **e/1-e irrational control:** \(360/e = 132.436599°\).
- **sqrt(2) irrational control:** \(360(\sqrt 2-1)=149.116882°\).
- **Quarter control:** \(90°\).
- **Third control:** \(120°\).
- **Half control:** \(180°\).
- **Development-fitted fixed angle:** one angular increment fitted using 0 h and 5 h only.
- **Nearest-available-space control:** use the same predicted radii and greedily place each child at the angle maximizing its minimum normalized distance from prior children. The first phase and handedness come from development frames.

All fixed candidates receive identical phase, handedness, radius and assignment allowances.

## Outcomes and gates

### Primary outcome

Mean Hungarian-matched 10 h Cartesian error divided by the observed 10 h parent radius.

### Secondary outcomes

- median and 90th-percentile Cartesian error;
- circular angular error after matching;
- normalized radial error after matching;
- minimum pairwise clearance;
- angular largest-gap and whole-parent coverage;
- collision/reoccupation count at 0.08 parent radii;
- successive signed angular-error compensation;
- error by inner, middle and outer radial thirds.

### Mandatory controls

- 2,000 deterministic shuffles of the 0 h↔5 h radial-order correspondence;
- broken-phase control, independently permuting the 0 h and 5 h phase relations;
- rotation-neutral random-angle generator with the same radii;
- leave-one-child-out development sensitivity;
- centre perturbation at ±0.02 parent radii;
- child-count sensitivity at 7, 8, 9 and 10 peaks;
- DR5-only post-result replication, clearly separated from the primary qDII result.

### Interpretation classes

1. **Phi-specific support:** exact Phi has the lowest primary error, beats 3/8, 8/21, fitted-angle and nearest-space controls, and lies below the 5th percentile of both shuffle nulls. It must remain the winner in at least three of four child-count sensitivities.
2. **Structured irrationality, not Phi-specific:** an irrational/fitted candidate clearly beats rational and shuffled controls, but exact Phi does not beat its close competitors.
3. **Packing/general recurrence:** nearest-space or fitted-angle control matches or beats exact Phi, or candidate ordering is unstable under sensitivity checks.
4. **No usable generator evidence:** fixed candidates do not beat the broken-order/random controls.

No visual resemblance to a spiral can upgrade the result.

## Evidential limits fixed in advance

- This execution contains one independently reconstructed meristem sequence, so even a Phi-specific pass is a **preliminary within-source result**, not a universal law.
- The raw detector removes the paper's golden-angle label prior, but microscopy, reporter dynamics, projection and peak extraction still shape the observable.
- A positive result must later replicate on untouched meristems or a genuinely independent whole-identity dataset.
- A negative result falsifies this exact full-identity instrument on this sequence; it does not by itself falsify every possible ARA placement of Phi.

