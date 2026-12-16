# When two groups share a clock

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [The moving parent](ARA_WHEN_THE_PARENT_IS_MOVING_2026-12-14.md) · [Open corrections](ARA_CORRECTIONS_AND_FOLLOW_UP.md)

**My strongest reading of the August oscillator work is that the ability to reconstruct a hidden wave changed at a real physical boundary in these recordings.** The separate questions are what that boundary was, what the recorder contributed, and whether the reconstructed children represented the parent.

## What Dylan wanted measured

In *Review ARA core claim*, 12 August at 10.18 am Brisbane time, Dylan asked “HOW the Di-ARA tracks and works and if it actually does record those wave systems it attempts to recover.” At 10.23 he asked that each measurement be connected to its future use. At 11.21 he pointed to the failures visible in the figures. The [16 August account](../FableConvo/SESSION_RECORD_2026-08-16_IRRATIONALITY_DI_ARA_AND_MUON_INFORMATION3.md#L464) preserves the difference between following one movement and running on without seeing the child.

The trail matters. [T357](../analysis/irrationality_path_calibration/T357_PENDULUM_IRRATIONALITY_DI_ARA_REPORT_2026-08-11.md#L13) found structure in the paired pendulum readings, yet the two arms often returned close to the same relative phase. Its single-arm reference uses that arm as its own partner in [the code](../analysis/irrationality_path_calibration/t357_pendulum_irrationality_di_ara.py#L188). The reference checks the instrument's treatment of self-return. [T358](../analysis/irrationality_path_calibration/T358_DETUNED_OSCILLATOR_IRRATIONALITY_DI_ARA_REPORT_2026-08-12.md) moved to deliberately mismatched oscillators. [T359](../analysis/irrationality_path_calibration/T359_EVENT_CLOCK_OSCILLATOR_IRRATIONALITY_DI_ARA_REPORT_2026-08-12.md#L9) used events to define the clock, with 9 of 11 records clearing its quality checks. Its frozen outcome was inconclusive. [T361](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_REPORT_2026-08-12.md) kept the actual waveform between events and asked Dylan's more direct question.

## What the apparatus connected

I checked the [original experiment and Figure 4](https://arxiv.org/pdf/2505.04714#page=12) against the project's [copy of the data key](../analysis/irrationality_path_calibration/T358_SOURCE_README.md#L6) and the [nine recorded settings](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L35). Ocampo-Espindola and colleagues used two groups of 40 oscillators. The stronger coupling lies within each group. A shared resistance couples the groups globally. The researchers found the two groups ran at the same frequency from **150 through 190 Ω** in this sweep. At 170 Ω one group still had one phase cluster and the other had two. [Their interpretation of the sweep](https://arxiv.org/pdf/2505.04714#page=14) is important for reading the ARA results.

This bears directly on Dylan's description of a knitted scarf. Electrode 1 participates in a larger connection to electrode 41. The wiring gives it a relationship to 42 as well. Pairing 1 with 41, 2 with 42 and so on is the [chosen measurement cut](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_PROTOCOL_v1_FROZEN.md#L7). The authors describe no privileged 1-to-41 wire. Using the next pair's stored movement changes whose history we consult while leaving us inside the same two connected populations.

The [earlier T358 protocol](../analysis/irrationality_path_calibration/T358_DETUNED_OSCILLATOR_IRRATIONALITY_DI_ARA_PROTOCOL_v1_FROZEN.md#L26) already named 170 Ω as its reference for closure. The match below is a retrospective comparison with known physics on the same nine recordings. It gives no independent blind discovery date for the band.

## What the recorder could see

- **During learning**, the first 60% of complete visible cycles supplied both waves. [Each cycle](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L295) was sampled at 64 times including both ends. Each channel's 5th and 95th percentiles in the learning period set its 0 and 2, with readings clipped at the poles. The visible channel's full-record thresholds identify cycle boundaries.
- **At the handover**, the whole visible wave A and the first two true points of B in each held-out cycle were supplied. [The recorder](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L145) uses both current positions, the visible wave's next step and the directions of A going out and B coming in. It takes the median next B movement among nine nearby stored cases. The polar angle and radius describe the path. They are not extra independent inputs to this lookup.
- **In T361**, each restored B becomes the input to the next step for 62 steps, then the next cycle gets two real entry points again. Error and correlation use [all 64 readings](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L226), including the two supplied values. This is reconstruction conditional on A. A forward forecast of both waves would require other information.
- **In the later [T361B diagnostic](../analysis/irrationality_path_calibration/T361B_LOCAL_RECORD_VS_FREE_RESTORATION_PROTOCOL_v1_FROZEN.md#L12)**, the actual current B position and its incoming direction are supplied anew at each step. The outgoing A step is still given. This measures how accurately one can follow an observed relationship. It cannot certify long periods without a fresh observation.

## What survived on the next rung

Each row below is one setting in the same experiment. The first two numeric columns are medians over pair-cycles. The last two score one aggregate curve per setting. The aggregate takes the median of the children at each fraction of the cycle. It is aligned in cycle time. The children need not be at the same laboratory instant.

| ΔR in Ω | Typical child correlation | Child RMSE | Aggregate correlation | Aggregate RMSE |
|---:|---:|---:|---:|---:|
| 0 | −0.1435 | 0.9912 | 0.0631 | 0.8384 |
| 50 | −0.0312 | 0.8555 | 0.3721 | 0.7236 |
| 100 | −0.0747 | 0.7967 | 0.3396 | 0.7800 |
| **150** | **0.9701** | 0.1388 | 0.5849 | 0.3766 |
| **170** | **0.9929** | 0.0689 | 0.4954 | 0.3862 |
| **190** | **0.9711** | 0.1369 | **0.9799** | **0.0791** |
| 240 | −0.0644 | 1.0368 | −0.5693 | 1.0566 |
| 290 | −0.0891 | 0.9776 | −0.9359 | 0.9518 |
| 340 | −0.0958 | 0.9846 | −0.9302 | 1.0693 |

[Saved child summaries](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_RECORD_SUMMARY.csv) · [Actual and reconstructed aggregate paths](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_PARENT_WAVES.csv) · [Aggregate construction](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L504). RMSE is root mean square error on the 0–2 diameter. Smaller is closer. Correlation measures how closely the traces rise and fall together.

**The waveform, movement and closure criteria picked out exactly the three sampled settings inside the published synchronisation range.** Only 190 Ω passed the aggregate requirement. In [the six frozen decisions](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_FROZEN_GATES.csv), the numbers of qualifying records were 3, 3, 3, 0, 3 and 1, against targets of 7, 7, 7, 5, 5 and 7. **The complete recorder failed all six gates.**

The useful puzzle is 170 Ω. A typical recovered child tracks extremely closely. The curve made from all the children tracks much less well. These quantities can differ because taking a median of individual scores and scoring a pointwise median are different operations. Two phase clusters could make the second especially sensitive to which children supply the middle value. That mechanism remains open. The strong negative aggregate correlations at 290 and 340 Ω deserve their own inspection before using the word *flip*. A negative correlation alone cannot show a geometric half-turn.

## How much did direction and identity contribute?

I compared the existing [record summaries for one step](../analysis/irrationality_path_calibration/T361B_LOCAL_RECORD_VS_FREE_RESTORATION_RECORD_SUMMARY.csv) with [the full cycles](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_RECORD_SUMMARY.csv). In the table, omitting the direction split still leaves the visible wave's **signed** next step in the lookup. That detail matters.

| Lookup or reference | Next-position RMSE at 170 Ω | Whole-cycle RMSE at 170 Ω |
|---|---:|---:|
| Same pair with four direction states | 0.0183 | 0.0689 |
| Same pair without the four-way split | 0.0408 | 0.0612 |
| Next pair's recorded history | 0.0782 | 0.8516 |
| Replay of last known training cycle | — | 0.0354 |

- Keeping the four directions gave lower one-step error at **all nine** settings. The recorder without that split had lower median whole-cycle error at **all nine**. Stepwise accuracy and accuracy after feeding a prediction back into the same rule can move in opposite directions. The saved results do not isolate why.
- The one-step reading cleared the descriptive bar in all nine records, with median direction agreement from 92.77% to 97.48% on non-flat steps. The next pair's history also cleared that bar in all nine. The exact pair made the biggest difference in the synchronised band. Away from it, a good local reading alone is weak evidence that the recorder found a unique relationship.
- At 150, 170 and 190 Ω, [replaying the last known training cycle with the same two entry readings](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L435) gave cycle errors of 0.0514, 0.0354 and 0.0661. These were lower than Di-ARA's 0.1388, 0.0689 and 0.1369. A repeating pattern already carried substantial information in precisely that band.

## Two points to fix before treating these as causal measurements

**The first unresolved direction.** [Amendment 2](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_PROTOCOL_v2_FROZEN.md#L9) fills an initial flat section with the first later non-flat direction. [Amendment 3](../analysis/irrationality_path_calibration/T361_IRRATIONALITY_DI_ARA_WAVE_RECORDING_PROTOCOL_v3_FROZEN.md#L6) requires an incoming child direction available at the time. In [the recursive decoder](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L195), the first two B readings alone set the initial state. A wholly flat pair defaults to positive. The hidden remainder of B is unavailable to that lookup.

[The one-step diagnostic](../analysis/irrationality_path_calibration/t361b_local_record_vs_free_restoration.py#L55) instead computes [the sign sequence](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L111) over each complete true child cycle before asking for the next step. In 2,671 of 11,139 held-out cycles the first change was flat. In 2,133 of those the first resolved sign was negative. Counting the initial flat runs, 5,343 of 690,618 lookups (0.77%) used a later sign. On the first non-flat step the direction being sought was itself used as the incoming label in 2,671 of 546,044 scored directions (0.49%). That small share cannot account for the bulk of the recorded agreement. The exact effect on each median remains unmeasured. At the first step this also gives the diagnostic information the recursive decoder lacks. T361 averages inherited signs across all steps while T361B scores non-flat outgoing changes only.

**One return in a joined record.** Within a single 64-point cycle, positions 0 and 63 are the two ends. [Joining full cycles](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L415) retains both copies of each shared endpoint. I verified 10,779 repeated joins. The same location in the next stored cycle is 64 rows away. Lag 63 therefore usually lands one sample early. The saved one-cycle diagnostic needs review. It is separate from the six [wave reconstruction gate calculations](../analysis/irrationality_path_calibration/t361_irrationality_di_ara_wave_recording.py#L526).

## What I will carry into testing

A shared clock can coexist with different phase groups. A strong local direction reading can coexist with a weak hidden path. Strong individual reconstructions can coexist with a poor group curve. Before interpreting a recovery, name which of those three relationships is being requested and whether the observer is given a new cut along the way.

I checked the source archive digest, all nine raw file hashes, event counts, child scales and entry histories, recalculated the saved summaries from 44,556 cycle-method rows and 1,080 local pair-method rows, and recomputed all six qualifying sets and the aggregate scores. [Read-only verification script](verify_ara_parent_motion_2026_12_14.py) with argument `wave`. I did not retrain the lookup, introduce a new measurement or rescore a corrected version. Git snapshot `58a1e91` on 13 August preserves this stage. The dated protocols and conversation supply the within-day order.
