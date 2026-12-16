# Local dark matter and galaxies

[T487 cosmic analysis](README.md) · [Earlier source audit](<../../../6.1 Terra/ARA_DARK_MATTER_AND_TWO_COSMIC_LANDMARKS_2026-12-13.md>)

Dylan asked to keep this work separate. I reran the historical programs and checked both May JSON results against the saved versions. They match. I did not collect or fit a new galaxy catalogue. No galaxy score entered the cosmic comparison.

| Source | Result reproduced | Interpretation |
|---|---|---|
| [118](replay/118_dark_matter_behavior.txt) | 9/9 on its scoring rules. The eight category points give a rank correlation of −0.857 and the five environmental entries give +0.900. | These are small supplied summaries with assigned scores. Their provenance and uncertainties would need to carry into a new test. |
| [118, tests 3–4](../../../archive/numbered_tests/118_dark_matter_behavior.py#L231) | The code compares 0.47 against 0 and 1.25 cm²/g. Test 4 is set to true. | [Harvey et al.](https://arxiv.org/pdf/1503.07675#page=1) report upper limits at different confidence levels. Both allow zero interaction. A literal pass flag adds no measurement. |
| [118, test 9](../../../archive/numbered_tests/118_dark_matter_behavior.py) | Converting the supplied 0.2 dex gives a 58.49% increase compared with 61.80% for φ − 1. | The conversion is exact given the supplied value. Its proximity to φ − 1 requires a catalogue check with the comparison population specified. |
| [119, test 6](../../../archive/numbered_tests/119_dark_matter_deep_dive.py#L581) | Four active examples average slope −0.15 and four quenched examples average −0.55. | The text expects steeper active centres and the code awards the opposite direction. Slopes alone give no radius for the transition to an outer profile. |
| [123](replay/123_mirror_structures_colocation.txt) | 8/10, including a miss on the supplied peak stellar-to-halo mass ratio, 0.023 vs 0.0020, and a proper-time fraction of 0.9323 vs 0.6180. | Keep the co-location proposal distinct from the two missed numerical targets. |
| [BL3](replay/243BL3_dark_mapping.txt) | The proposed sequence includes φ² for clusters, φ³ for groups and φ⁴ for galaxies. The supplied Coma ratio alone is 5.67 against 2.618. | The cosmic comparison in that ladder uses D/V while the local ones use D/B. The participant has changed. No universal radius or aperture follows from the cosmic numbers. |
| [Rotation](replay/galactic_rotation_phi_test.txt) | The adopted Milky Way points give global κ/Ω = 1.385 and median 1.334. The circular carrier reads 1. | The strict φ assignment failed. Keep orbital motion separate from the rate of small radial excursions. |
| [Structure timing](replay/galactic_structure_time_phi_test.txt) | Best listed four-arm crossing period is 0.640 of the orbit, compared with 1/φ. Best listed bar-speed ratio is 1.470 versus φ. | Strict central values did not support φ. Candidate selection and uncertainty matter. |

**Question reserved for later.** Does the measured reach of visible activity tell us the radius of a dark core after accounting for stellar size, mass and formation history? Preserve the predicted direction beforehand. Estimate the visible length without consulting the fitted dark core, then use independent dynamical information for the core. That would test a local relational claim while leaving the cosmic arithmetic untouched.
