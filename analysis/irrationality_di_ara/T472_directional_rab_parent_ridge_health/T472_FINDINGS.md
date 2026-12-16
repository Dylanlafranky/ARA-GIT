# T472 findings — directional RAB and parent-ridge health

## Result in one sentence

The engine data support **gross recent A/B mixing** and a **ridge-local directional association**, but not a general identity-level claim that directional `R_AB` reliably warns of future parent-coherence loss.

## What was measured

- `A_C = C_slow`: slow exhaust/catalyst retention, used as the Connection-facing child.
- `B_M = 2 - C_fast`: fast CO2/O2 departure, used as the Movement-facing child.
- `C_parent = sqrt(C_fast*C_slow)`: integrated active combustion–exhaust coherence.
- `D_parent = 2-C_parent`: parent displacement from the development-frozen healthy output reference.
- `R_A→B`, `R_B→A`: matched directed changes accumulated causally over the preceding two seconds.
- `G_AB`: unsigned gross exchange.
- `beta_AB`: signed exchange orientation.

The two child coordinates come from physically separate fast-gas and slow-thermal channel pairs. `B_M` is not the complement of `A_C`. It remains a movement/departure proxy, not Time itself.

## Primary frozen test did not pass

At the predeclared one-second horizon on 13 held-out source trajectories:

- gross-exchange RMSE: `0.454241`;
- directed-RAB RMSE: `0.453671`;
- improvement: `0.000571` ARA units, or about `0.13%` of the gross-model RMSE;
- trajectory-bootstrap 95% interval: `−0.000633` to `+0.002008`;
- circular-shift alignment p-value: `0.00498`.

Direction therefore tracks correct event chronology, but its incremental forecast gain is too small and too identity-dependent to clear the frozen support rule. At two seconds it is actively worse than gross exchange by `0.001541` RMSE (95% bootstrap interval `−0.003462` to `−0.000701`).

## Gross exchange is the more transferable result

At one second, the model ladder on untouched trajectories is:

| Model | Holdout RMSE | R² |
|---|---:|---:|
| Persistence | 0.563518 | ~0 |
| Parent + controls | 0.471431 | 0.3001 |
| Instantaneous A/B | 0.467067 | 0.3130 |
| Gross exchange | 0.454241 | 0.3502 |
| Directed RAB | 0.453671 | 0.3519 |

The recent amount of mixing adds useful information beyond current parent state and instantaneous phase allocation. Splitting that exchange by direction adds almost nothing across the complete event windows.

## The ridge-specific hunch remains interesting

Within the frozen descriptive band `|A_C-B_M| <= 0.10`, there are 586 holdout samples from 10 trajectories. `beta_AB` is positively associated with one-second future parent displacement:

- Spearman `rho = 0.218`;
- trajectory-bootstrap 95% interval: `0.049` to `0.265`.

So near child equality, greater `A→B` dominance is followed by larger parent displacement. This is consistent with the proposed inefficiency reading, but it is secondary evidence: the band is a descriptive slice, it omits three holdout trajectories, and it does not make the whole-cycle directional model predictive.

## A crossing is recurrent but not unique

All 70 holdout events cross `A_C=B_M`, but they produce 575 crossings:

- 14 before cutoff;
- 184 during cutoff;
- 377 during restoration.

Most events therefore oscillate across the equality line multiple times. The scientifically useful object cannot be “a crossing” alone. It must include direction, gross exchange, event stage, parent state and probably a receiver/closure condition.

## Lead time is only one sample

Using development non-cutoff 95th-percentile thresholds, all 70 holdout events are evaluable. The fast Movement child leads parent displacement by a median `0.1 s`, but is first in only `51.4%` of events. At a 10 Hz sampling rate, the median lead is one sample and is not robust enough for a general early-warning claim.

## Controls and audit

- Reversal swaps full-window `A→B` and `B→A` totals to numerical precision; signed beta changes sign.
- The correctly aligned directional history beats all 200 circular shifts at one second, showing real chronological alignment.
- Matched non-cutoff windows do not reproduce the same gross-exchange burst: the holdout median display coordinate at +2 s is `1.861` for true cutoff and `0.276` for matched non-cutoff windows.
- Independent validation passes 16/16 checks against raw event eligibility, source split, saved metrics, uncertainty, reversal, pseudo-events and claim status.

## Interpretation for the theory

T472 supports the separation introduced in theory §14.4:

1. instantaneous A/B balance describes state;
2. gross exchange distinguishes active mixing from a quiet/stalled state;
3. direction becomes informative near a specific mixing landmark;
4. the parent integrates that activity, but this source offers almost no robust child lead;
5. realised parent function is still missing.

The next test should therefore not simply add more directional history. It should condition direction on a learned ridge neighbourhood and add an independent realised output. A suitable source needs simultaneous fast and slow children, a parent function such as torque/delivered power/capacity, repeated recovery or degradation cycles, and physically separate holdout identities.

