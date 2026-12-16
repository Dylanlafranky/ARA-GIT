# T461 chart contract

All plots must show units, scales, identity/medium, and whether the result is calibration, prospective, exploratory, or excluded.

1. **Evidence-role map** — source, medium, parent candidate, children, target, evidence status, analysed rows/cells.
2. **Yeast model MAE** — grouped bars for state (A), change (B), additive (A+B), and relation (R_{AB}), separated by split and outcome.
3. **Yeast relation gain** — relation-minus-additive cell-bootstrap mean gain with 95% intervals; zero shown explicitly.
4. **Yeast individual prefixes** — actual remaining lifespan and all four predictions for representative holdout cells; no endpoint appears in predictors.
5. **Yeast state–change plane** — observed prefixes plotted by state position and local interval change, coloured by whether the relation model improves absolute error.
6. **Quasar lag selector comparison** — published delay and three selector delays for every branch.
7. **Quasar future transfer** — holdout improvement over zero lag for each selector and branch.
8. **Quasar child dependence** — development dispersion versus correlation, with selected candidates marked; this exposes whether the two proposed children are independent.
9. **Cross-medium result ladder** — exact calibration, prospective yeast, exploratory quasar, and excluded fly shown without pooling raw measures.
10. **Source-data preview** — first ten reviewed analytical rows with provenance and grain.

Palette policy:

- state/connection (A): blue `#3979c7`
- change/movement (B): orange `#d9822b`
- additive (A+B): grey `#7b818a`
- relation (R_{AB}): purple `#8d5ac7`
- exact/calibration: teal `#238b8d`
- excluded/failed transfer: red `#c94b4b`

Chart titles are descriptive rather than verdict-shaped. The nearby report text carries interpretation.
