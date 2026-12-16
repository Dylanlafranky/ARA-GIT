# T432 — Extraction and Model Amendment A (Frozen)

**Frozen:** 25 August 2026, after E35 development and before extracting or opening any E37 holdout image

**Parent protocol:** `T432_PERSISTENT_MERISTEM_LINEAGE_PROTOCOL_FROZEN.md`

## Why this amendment exists

The parent protocol deliberately left image-specific thresholds to the E35 development identities. This amendment records every such choice, the development-fitted competitor, and the treatment of ambiguous lineages. All settings below are now fixed for E37-LD-SAM5 and E37-LD-SAM7.

The eight E37 raw CZI files have been downloaded and checksum-verified, but no E37 image has been extracted, rendered, opened, segmented, linked, or scored before this freeze.

## Frozen extraction

1. Read the five CZI channels in source order: DII, PIN1, PI, TagBFP, CLV3.
2. Collapse Z consistently to maximum and mean projections. The tracking instrument uses the maximum projection.
3. Robust-normalize each channel independently by its 1st and 99th percentiles.
4. Use PI as the registration/lineage channel, PIN1 as the independent connection-orientation channel, and CLV3 only as a parent-centre crosscheck.
5. The detector is candidate-blind: no Phi, rational, fitted, or packing angle enters extraction, registration, detection, or linking.

## Frozen parent and child detector

- Parent-centre crosscheck: Gaussian-smoothed CLV3 maximum restricted to the central 70% of the image. This prevents a saturated edge fragment in E35-LD-SAM6 0 h from replacing the central meristem identity.
- Parent tissue image: Gaussian filter with sigma 7 pixels applied to `0.65 * PI + 0.35 * PIN1`.
- Parent boundary radius: the first radial-mean minimum searched from 180 to 360 pixels about the centre.
- Child annulus: parent radius +10 to parent radius +175 pixels.
- Angular profile: annulus mean smoothed circularly with sigma 8 bins.
- Candidate peaks: minimum distance 50 bins and minimum prominence 0.012 after robust normalization.
- Retain at most the seven most prominent peaks, but never force seven. Unmatched observations are explicit births or dropouts.
- Child radius within a peak sector: strongest tissue response inside a plus/minus 16-degree wedge.

## Frozen PI registration and lineage linking

- Each later PI polar signature is registered directly to its identity's 0 h PI signature.
- Polar signature: 720 angular bins (0.5 degrees each), 120 radial samples from 0.20 to 1.05 parent radii.
- Allowed acquisition rotation search: minus 40 to plus 40 degrees.
- Link cost is the sum of:
  - registered angular separation / 25 degrees;
  - 0.35 times normalized radial separation / 0.25 parent radii;
  - 0.15 times the standardized Euclidean difference of local PI mean, PI standard deviation, PIN1 mean, and PIN1 standard deviation.
- Accept a link only if registered angular separation is at most 35 degrees and total link cost is at most 3.0.
- Mark a link ambiguous if its angle exceeds 25 degrees or the next-best cost margin is below 0.15.
- A lineage is persistent after at least three consecutive observations across 0, 5, 10, and 14 h.
- A lineage containing any ambiguous link is excluded from primary model fitting and primary target scoring. It remains visible and reported in QA rather than being silently discarded or forced.
- Birth order is first appearance; ties at the first time are ordered from outer to inner radius, then by registered angle. Later unmatched births append in outer-to-inner order.

## Frozen generator and score construction

- Within each identity, 0 and 5 h set phase, handedness, and individual radial velocity.
- Fixed candidates learn only phase and handedness per identity.
- E35 fitted recurrence search range: 45 to 180 degrees in 0.05-degree increments.
- **Frozen development-fitted increment:** 114.15 degrees.
- Persistent-child primary score: identity-balanced mean Cartesian error in parent-radius units.
- A new child first observed after 5 h has no causal early radial history. Its angular sector is therefore scored without borrowing its observed target radius. The new-child score is identity-balanced angular MAE.
- All fixed candidates remain exactly as declared in the parent protocol.

## E35 development QA and results used to freeze the instrument

| Identity | Persistent at 14 h | Entire-lineage unambiguous fraction | Parent radius range |
|---|---:|---:|---:|
| E35-LD-SAM4 | 6 | 100% | 281–292 px |
| E35-LD-SAM6 | 5 | 80% | 302–359 px |

The E35 quality gates pass, although the four-frame series is one observation shorter than the preferred six-frame chain and one SAM6 persistent lineage is excluded as ambiguous.

Development is not evidence for the untouched transfer claim. It records the following warning before E37 is seen:

- At 14 h persistent-child scoring, the fitted 114.15-degree recurrence ranked first; quarter-turn ranked second; exact Phi ranked seventh of nine.
- One newly detected E35 14 h child was closest to quarter-turn; a single child is underpowered and not a transferable conclusion.

These outcomes prevent retrofitting the extraction to rescue Phi on E37.

## Frozen implementation hashes

- `develop_t432_lineage_detector.py`: `35514EC7928AD50E6B075B00ABD2A9BE4AEE05EBBBA495DA528BC305EE3CCE62`
- `track_t432_persistent_peak_lineages.py`: `A196A6731D2431D6B500CA8892C95CDB0B55DEEA65FCBAE3D000E32F26B8B576`
- `score_t432_generators.py`: `C9224786B11EA86EF825FC427008FCCB2C9E7B0496F8AE129CFBAD5A5D2D07EE`
- `extract_t432_projections.py`: `F77C51D2EE372E6892ED5FD1C002CD5B4923DAC71D262EC41DAE6E903F677C4E`
- `T432_SOURCE_MANIFEST.json`: `8D0E109DEF9D47132ED6D77D6B5A7B1F2F7EF776DBA0A28FF1F5DD37989EAC71`

Any later change creates Amendment B and cannot replace this frozen evaluation.
