# T465 findings — information transfer, connection quality and rock failure

## Result in one sentence

Repeated active ultrasonic responses recover a nested connection-child transition that precedes peak-stress rock failure and materially improves distance-to-handover estimation, but mechanical `R_AB` does not add independent value and the current geometry does not recover chronological direction.

## Relational address

- **Parent:** one sandstone specimen during continuous loading.
- **Repeated child input:** one fixed-source ultrasonic pulse, approximately every 10 seconds.
- **Connection children:** transmissivity `T`, total energy `E_T`, coda energy `E_C`, cumulative velocity response `dv/v` and decorrelation `K`.
- **Mechanical historical relation:** accumulated development-scaled stress–strain arc minus resolved displacement, `R_AB_mech = S-D`.
- **Nested child landmarks:** pre-failure `T`, `E_T`, `E_C`, `dv/v` maxima and `K` minimum.
- **Independent parent handover:** peak differential stress, displayed at parent ARA 2.

## Geometry recovered

All five connection children turn before the physical parent handover in all eight experiments. In the untouched RF614 and RF615 specimens, their complete landmark ranges are `0.85–1.35` and `0.90–1.25` on the parent 0–2 address. This is consistent with a connection-child handover clustered around the parent ridge, followed by continued loading until the parent-scale failure at 2.

The exact coordinate is not universal. Across all eight specimens, pressure and fracture style shift individual landmarks substantially. The replicating relation is:

\[
\text{connection strengthening}
\rightarrow
\text{connection-child turn/reorganisation}
\rightarrow
\text{continued parent loading}
\rightarrow
\text{peak-stress parent failure}.
\]

This agrees with the established physical account: compaction and pore closure initially preserve more transmitted wave; microfracture formation then increases scattering/attenuation; the microfractures later connect into a macroscopic shear fracture near peak stress.

## Frozen forecast results

Six specimens fit development-only models; RF614 and RF615 are untouched replicate holdouts.

| Model | Holdout MAE | Holdout R² | MAE change vs mechanical state |
|---|---:|---:|---:|
| Mechanical state | 0.1003 | 0.8186 | reference |
| State + mechanical `R_AB` | 0.1045 | 0.8053 | −4.2% |
| State + connection array | **0.0844** | **0.8755** | **+15.8%** |
| Additive | 0.0890 | 0.8592 | +11.2% |
| Gated `R_AB × connection-loss` | 0.0903 | 0.8542 | +10.0% |

Every connection child helps separately, improving MAE by 4.4–8.5%. Transmissivity is strongest alone. Their joint 15.8% gain shows that connection quality is an array rather than a renamed single measurement.

The proposed interaction is not the best model. `R_AB_mech` alone worsens prediction; adding it gives back part of the connection-array gain. The missing T464 variable can plausibly be connection quality, but this specific mechanical excess is not established as its parent control.

## Chronology controls

On identical row support, true chronological alignment has MAE `0.0934`. It beats 95.6% of 1,000 within-specimen circular shifts (`p=0.044` one-sided), but it does not enter the frozen best 2.5% tail. A fully time-reversed connection history scores `0.0861`, better than true chronology.

The broad connection shape therefore contains distance-to-event information while remaining approximately reversible to the current model. This blocks a claim that T465 has recovered the arrow of Time.

## Gates and interpretation

Four of six frozen gates pass. The two failures are exactly the direct chronology tests. Although the numerical ledger reaches the protocol's within-medium tier, the post-result audit is stricter because:

1. connection-only beats the theory-specific gated model;
2. time reversal beats true chronology;
3. only two high-pressure specimens are untouched holdouts.

The defensible interpretation is **strong within-source event-localising connection geometry, with direction and `R_AB` mechanism unresolved**.

## Validation

The independent validator passes 113/113 checks without importing the analysis module. It reloads all eight raw processed source sets, reconstructs physical event indices and every mechanical `R_AB` path, refits combined and per-holdout models, verifies null quantiles and rebuilds all gates.

## Next cut

Freeze a causal orientation variable that distinguishes the rising compaction side from the falling fracture-damage side using trailing observations only. Test whether that sign resolves time reversal in RF614/RF615 before transferring the exact construction to the 15-experiment Utah FORGE passive rupture bank.

The next question is not whether connection response matters. T465 shows that it does. The next question is whether ARA can determine **which side of the nested connection-child handover the parent currently occupies**.
