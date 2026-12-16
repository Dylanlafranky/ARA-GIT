# T466 findings — vertical RRDD/RAB connection mediation

## Outcome first

T466 recovered an ordered vertical relationship, but not a transferable predictor and not a completed mediation chain.

The connection-quality child and the historical vertical path each add parent-relevant information after the simpler state variables are present. Chronological ordering also matters. However, the measured grandchild energy state does not predict the later connection-quality change, and the combined model does not beat the simplest development-mean forecast on untouched cells.

This is therefore a useful geometry result and a failed predictive/causal claim—not a blanket failure of the test.

## Exact relational address

- **Parent identity P:** one physical Li-ion battery cell followed across its run-to-failure history.
- **Repeated child:** one matched charge/discharge cycle.
- **Grandchild G:** the paired accepted-charge and delivered-discharge energy state for that cycle; thermal burden is retained as a separate damage proxy.
- **Connection-quality child C_Q:** the most recent *prior* electrochemical impedance measurement, using Re and Rct. No future EIS observation is used.
- **Parent handover landmark:** the first measured discharge capacity at or below 1.4 Ah. This is NASA's engineering end-of-life threshold used as an ARA crosswalk, not an ontological proof of identity termination.
- **Vertical history R_AB^(G:P):** excess path length over direct displacement in the grandchild-to-parent plane, measured over a frozen local eight-cycle window.
- **Forecast target:** parent capacity loss over the next five discharge cycles.

The development cells are B0005 and B0006. B0007 and B0018 are untouched physical-cell holdouts.

## What the data force us to say

### 1. The combined relation improves a fitted state/clock model, but does not transfer well enough

- State/clock baseline MAE: **0.04496 Ah**.
- Combined grandchild + connection + vertical-history MAE: **0.03032 Ah**.
- Relative improvement over the fitted state/clock model: **32.55%**.
- Simple development-mean reference MAE: **0.01928 Ah**.
- Combined model relative to that simple reference: **57.29% worse**.
- All fitted holdout R-squared values are negative; combined R-squared is **-0.627**.

So the richer relational model finds structure, but its numerical calibration does not transfer to the two untouched cells.

### 2. The proposed G -> C_Q -> P mediation chain is incomplete

- Predicting later connection change, the connection-only baseline MAE is **0.01917**.
- Adding the grandchild state gives **0.01953**, or **1.89% worse**.
- For the parent forecast, adding C_Q after the grandchild state improves MAE by **29.02%**.
- Adding vertical history after the grandchild and C_Q improves MAE by another **14.33%**.

This places information at C_Q and R_AB for the parent outcome, but this particular G coordinate does not supply the first predictive link. The data therefore do not yet justify saying that the measured grandchild state causes connection degradation which then causes the parent handover.

### 3. The history is genuinely ordered

- Actual combined MAE: **0.03032 Ah**.
- History-only circular-shift control median: **0.03223 Ah**, empirical **p = 0.00999** over 1,000 shifts.
- Whole relational-block circular-shift median: **0.03973 Ah**, empirical **p = 0.000999**.
- Reverse-history descriptive MAE: **0.03173 Ah**, slightly worse than forward history.

Chronology matters inside the fitted relational construction. It does not rescue the failed comparison with the simple development-mean reference.

### 4. There is no universal C_Q handover threshold in this cohort

At the handover/censoring landmarks:

| Cell | Event | Capacity (Ah) | C_Q damage ARA | G_DD | Local R_AB display |
|---|---|---:|---:|---:|---:|
| B0005 | observed EOL crossing, cycle 124 | 1.3967 | 2.000 | 0.916 | 0.700 |
| B0006 | observed EOL crossing, cycle 108 | 1.3952 | 1.697 | 0.904 | 0.529 |
| B0007 | right-censored near-EOL endpoint, cycle 167 | 1.4325 | 2.000 | 0.920 | 0.343 |
| B0018 | observed EOL crossing, cycle 96 | 1.3969 | 0.000 | 0.910 | 0.966 |

B0018 reaches the parent landmark without the large measured connection-damage coordinate seen in B0005-B0007. That could reflect sparse EIS cadence, a different degradation mode, or a limitation in the C_Q construction. It rules out treating one C_Q value as a universal handover gate here.

## Scope correction: this is only RRDD-shaped

The NASA source directly observes replenishment-like charge acceptance, discharge traversal/spend, thermal burden, impedance and parent capacity. It does **not** independently observe repair. Capacity rebound cannot be relabelled as repair without circularity.

Accordingly, T466 tests a partial RRDD-shaped balance. A full repair + replenishment versus degradation + damage Di-ARA still needs a controlled source with an independently measured recovery/repair intervention.

## Data-quality result

- Official archive: 38 MAT files resolving to 34 unique cells.
- B0025-B0028 occur in two archive branches and are treated as duplicate copies, not independent replications.
- Primary cohort: 636 discharge observations with complete charge pairing; 579 rows have a causal preceding EIS observation.
- Five finite low-charge-energy anomalies are retained and development-winsorized rather than deleted.
- Independent validation: **18/20 checks passed**.
- Failed checks are exactly the two substantive claims above: beating the simple reference and completing G -> C_Q.

## Recommended next cut

The next test should not add another arbitrary gate. It should improve the missing measurement:

1. Replace the compressed Re/Rct connection child with the full complex EIS spectrum or a physically oriented multi-frequency impedance child.
2. Use a larger like-for-like cohort with the same temperature, discharge regime, stopping rule and EIS cadence.
3. Preserve the physical-cell holdout and require the combined relation to beat both zero-change and development-mean references.
4. For a genuinely complete RRDD test, use a controlled rest/recovery or maintenance intervention that observes repair independently.

## QA status

The report artifact passed schema and packaging checks. Browser visual inspection is **structural-only** because the in-app browser blocks direct `file://` navigation and the packaging runtime had no headless Chromium. No claim of pixel-level rendered QA is made.
