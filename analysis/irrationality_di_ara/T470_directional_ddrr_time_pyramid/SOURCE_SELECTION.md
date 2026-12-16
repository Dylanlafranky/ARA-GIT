# T470 source selection

## Development source: repeated degradation and recovery in one PEM fuel cell

**Record:** *Rejuvenation of Fuel Cells*, Zenodo DOI `10.5281/zenodo.3631173`.

**Why it is selected:** one conditioned 50 cm2 PEM fuel cell is followed from beginning of life through 20,000 voltage-stress cycles. Every 2,500 cycles the experiment pauses for an intentional recovery interval. Polarization, EIS, CV and LSV diagnostics are recorded before and after the interruption. The schedule therefore observes both the outward loss interval and inward recovery interval around the same identity and handover.

**Usable repeated children:** eight primary 2,500-cycle stress/recovery children, plus two additional recovery-only observations at 10,000 and 15,000 cycles. The latter are sensitivities, not complete DDRR children, because no new stress interval precedes them.

**Raw files used:**

- 19 polarization files (`.fcd`);
- full EIS sweeps and DC-point companions (`.fcd`);
- 18 CV files (`.mpr`); the post-7,500-cycle CV file is absent;
- 19 LSV files (`.mpr`);
- the project methods/results PDF and Zenodo metadata.

**Strength:** the before/after diagnostic pairing directly distinguishes recovery from uninterrupted ageing. Four physical diagnostics view structural retention, transport resistance, input-output performance and crossover.

**Limitation:** all interventions belong to one cell. Repeated children are not independent biological or physical identities. Shutdown procedure and soak duration change across the sequence, so chronology is partly confounded with intervention type.

## Transfer source: independent 2,300-hour PEM stack EIS record

**Record:** *Underlying data of the paper “Spatially Resolved Electrochemical Characterization of a PEM Fuel Cell Stack During Durability Testing”*, Zenodo DOI `10.5281/zenodo.20715542`.

**Why it is selected:** an independent stack provides whole-stack and spatially resolved EIS at beginning of life, 1,150 h and 2,300 h. The small EIS archives retain raw ASCII sweeps and repeated scans at a matched nominal load.

**Transfer role:** it tests whether the Connection-integrity construction and its spatial heterogeneity remain meaningful in a different cell architecture and much longer ageing regime.

**Transfer boundary:** the source does not record paired intentional repair/replenishment episodes at every age. It cannot replicate the four-channel directional DDRR ledger or the proposed Time-facing complement. It is a partial middle-layer transfer only.

## Rejected as the primary transfer

The published 1,008-hour Tongji single-cell dataset was considered because it has repeated polarization curves before and after 12-hour rests. Its cited Mendeley identifier currently resolves only as an unavailable draft/no-snapshot record from this environment. The article is retained as contextual evidence, but inaccessible raw files are not used to manufacture a transfer result.

