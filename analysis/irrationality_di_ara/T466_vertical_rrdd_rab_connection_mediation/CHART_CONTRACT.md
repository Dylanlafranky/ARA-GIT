# T466 chart contract

Primary surface: self-contained technical HTML report generated from canonical `artifact.json`.

Palette: blue for parent/current state, orange for replenishment/spend, pink for connection damage, olive for historical `R_AB`, dark neutral for clocks and references. Line style, markers, direct labels, and reference rules must preserve meaning without color.

## Planned visuals

1. **Relational address and source separation**
   - Form: compact definition table plus narrative.
   - Question: what exactly is parent, child, grandchild, and handover?
   - Requirement: independently recorded channels must be visibly distinguished from derived coordinates.

2. **Raw lifespan histories**
   - Form: multi-series line/small-multiple data.
   - X: discharge index.
   - Y: capacity Ah, `Re`, and `Rct` in separate readable views.
   - Series: battery id, with development/holdout status retained.
   - Reference: 1.4 Ah EOL landmark.

3. **RRDD-shaped grandchild energy plane**
   - Form: scatter.
   - X: `G_RR`; Y: `G_DD`; grouping: battery id or phase where readable.
   - Explicit caveat: the anti-diagonal is forced by `G_RR + G_DD = 2`.
   - Context fields: charge Wh, discharge Wh, thermal burden, capacity, cycle.

4. **Independent vertical grandchild-parent geometry**
   - Form: chronological scatter/trajectory table-backed chart.
   - X: grandchild `G`; Y: parent degradation ARA.
   - Goal: show whether the cell revisits grandchild states while the parent moves, producing historical path excess.

5. **Connection child against parent state**
   - Form: scatter with phase/cycle context.
   - X: connection-damage ARA or log resistance; Y: parent degradation ARA.
   - Goal: reveal whether independently measured connection loss bridges grandchild and parent.

6. **Historical relation through the lifespan**
   - Form: line.
   - X: discharge index; Y: `R_AB_local8`, cumulative `R_AB`, and future five-cycle parent loss in aligned panels/data.
   - Goal: show the windows leading up to and after parent handover.

7. **Handover-window close-up**
   - Form: event-aligned line.
   - X: cycles relative to first `capacity <= 1.4 Ah`.
   - Y: parent degradation, connection damage, grandchild state, and local `R_AB` as separate same-scale coordinates.
   - Non-crossing B0007 remains visible as a near-EOL censored example, not silently dropped.

8. **Frozen holdout model comparison**
   - Form: bar.
   - Y: holdout MAE and relative improvement.
   - Categories: baseline, grandchild, connection child, history, combined.
   - Exact pooled and per-cell values retained in the backing dataset.

9. **Mediation-compatible lag checks**
   - Form: coefficient/effect comparison bar or compact table if uncertainty cannot be honestly charted.
   - Goal: show which direction of the proposed `G -> C_Q -> P` chain is supported.

10. **Chronology controls**
    - Form: distribution/empirical-rank visual.
    - Compare chronological result with circular shifts and reverse history.
    - Goal: distinguish historical ordering from a static lifespan trend.

11. **Source quality and regime boundary**
    - Form: table plus concise bar where useful.
    - Show physical cells, repeated rows, channel coverage, duplicates, and why later NASA cohorts are not pooled into the primary result.

Every chart receives an adjacent paragraph stating: exact relational address, how to read it, what it supports, and what it cannot establish.
