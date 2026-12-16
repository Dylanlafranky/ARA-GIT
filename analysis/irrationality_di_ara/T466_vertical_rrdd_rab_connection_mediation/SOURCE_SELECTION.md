# T466 source selection

## Decision

Use the official NASA Prognostics Center of Excellence **Battery Data Set**, primary cohort B0005, B0006, B0007, and B0018.

The source contains three independently acquired operation types on the same physical cells:

- charge and discharge waveforms at about 10 Hz;
- electrochemical impedance spectroscopy (EIS), including electrolyte resistance `Re` and charge-transfer resistance `Rct`;
- discharge capacity, with a published end-of-life criterion of 1.4 Ah (30% fade from the 2 Ah rating).

This is the first candidate in the current lineage that can keep the three relational rungs substantially separate:

1. **grandchild input/spend state:** charge energy, discharge energy, and thermal burden;
2. **child connection quality:** independently measured EIS resistance;
3. **parent persistence:** independently measured discharge capacity and published end-of-life crossing.

## Exact ARA address

- **Parent identity `P`:** one physical 18650 battery cell across its run-to-failure history.
- **Repeated child cycle:** one matched charge-discharge cycle.
- **Grandchild balance `G`:** replenishment versus traversal/spend, with thermal burden kept as a separate damage child.
- **Connection-quality child `C_Q`:** `Re` and `Rct` from the latest EIS observation available before the discharge.
- **Parent handover:** first capacity observation at or below 1.4 Ah. This is a scientific end-of-life landmark, not proof of an ontological ARA singularity.
- **Vertical historical relation `R_AB^(G:P)`:** excess path travelled in the causal grandchild-parent plane relative to direct displacement.

## Independence and limits

The channels are independently recorded, but they are not experimentally isolated causes. The cell operating protocol affects all channels, so results are descriptive and predictive unless an intervention contrast supports stronger wording.

The source does **not** directly label repair. T466 therefore does not pretend to observe a complete biological `Repair + Replenishment` term. It measures:

- replenishment directly from accepted charge energy;
- traversal/spend directly from discharged energy;
- thermal burden as a separately observed damage proxy;
- rebound/recovery only as a sensitivity analysis, because capacity rebound is derived from the parent channel and is not independent.

Accordingly, the primary term is an **RRDD-shaped energy-and-damage cut**, not a completed universal RRDD identity.

## Source quality profile

The full NASA archive contains 38 MAT files representing 34 unique battery ids. B0025-B0028 are duplicated across two nested archives; the copies are treated as duplicates, not replications.

All 38 files contain charge, discharge, and impedance profiles, but later cohorts use different temperatures, load currents, voltage cut-offs, experiment stop conditions, and in some cases unexplained zero or extremely low capacity readings. The primary cohort is selected because it has:

- consistent room-temperature acquisition;
- 636 discharge observations across four cells;
- complete charge pairing for every discharge;
- 579 discharge rows with a preceding EIS measurement;
- three cells that cross the 1.4 Ah parent landmark and one that approaches it;
- no zero-capacity rows.

The other 30 unique cells are retained for source auditing and possible regime-transfer sensitivity, not pooled into the primary model as if they were like-for-like observations.

## Frozen split

- Development cells: **B0005 and B0006**.
- Untouched holdout cells: **B0007 and B0018**.

B0007 tests same-cadence transfer. B0018 is a harder transfer because its EIS cadence is substantially sparser.

## Canonical public sources

- NASA Prognostics Center of Excellence Data Set Repository, Battery Data Set.
- NASA Open Data Portal, Li-ion Battery Aging Datasets.
- Local source archive: `source/NASA_5_Battery_Data_Set.zip`.
- Primary cohort README: `source/nasa_all/1. BatteryAgingARC-FY08Q4/README.txt`.

## Analytical risks

- Four physical cells are not enough for a universal physical claim.
- Rows within a cell are repeated observations, not independent biological-style subjects.
- Capacity depends partly on the discharge voltage threshold; the current discharge endpoint is retained as a control.
- Forward-filled impedance can become stale. Impedance age is visible and included as a control; rows without any prior EIS are excluded.
- The 1.4 Ah endpoint is a published engineering threshold. Calling it a parent handover is an ARA crosswalk, not established battery terminology.
- Capacity rebound is observational and can reflect measurement/operating variation rather than repair.
