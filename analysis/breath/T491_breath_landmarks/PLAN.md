# T491 · Where does a breath turn?

18 December 2026 · Dylan asked to move to organic motion while continuing the landmark question. Terra chose respiration, tests, signal rules and tolerances. [June breathing work](../BREATHING_PHI_TEST.md) · [Earlier position method](../../coupled_springs/T490_linear_motion/README.md)

## Data and scope

The [Fantasia Database](https://physionet.org/content/fantasia/1.0.0/) has 40 resting participants. Use the vertical reading of the respiration channel, minutes 30–40. Discard the first minute of this excerpt from scoring. Use the 20 f1 records for development. Hold the 20 f2 records apart until the program and comparisons have been fixed. Both sets contain ten participants from each age group. The June report used early sections of this database. This is new analysis of existing public records. The groups are from the same archive. We may see file metadata and integrity information before analysis.

Our targets are high and low turns of the recorded waveform. Sensor polarity, respiratory flow, true lung volume and clinical state are outside this test. Use the words rise and fall. Do not assume one means inhalation in all records.

**Metadata check before analysis.** The archive overview says 250 Hz. The header for f2y02 specifies 333 Hz. Read each native sampling frequency from its header. Take 600 seconds at that rate and retain the rate for all timing and filters. No resampling.

## Rules to carry over

1. Smooth with a trailing 200 ms mean. Use a directional change detector. At each confirmation, freeze the reversal threshold for the next turn at 20% of the range between the 10th and 90th percentiles over the preceding 30 seconds. Confirm a high on a retreat of that size and a low on a rebound. A confirmation allows the previous extreme to become known. A plateau gets the midpoint of its first and last occurrence. Use both directions and all detected turns with sufficient history. Check sensitivity with a trailing 80 ms mean and with a 30% threshold. No symmetric pass over future samples.
2. Set the diameter from the previous high and low before the new turn. Low is 0, high is 2. Call d the distance from the old pole that the signal is approaching. Use 0.25, 0.50, 0.75 and 1.00. A secondary map uses 0.05 to 1.00 in 0.05 steps. Record missing marks. Keep large excursions.
3. Estimate the turn time at the first incoming passage through each mark. Use straight interpolation to locate its timestamp. An estimate is available only once the crossing and the preceding extreme have both been confirmed. The T490 rule adds H × arccos(1 − d) / π to the crossing time. Compare the last half's duration H with the last duration **in the same direction**, given June's evidence of asymmetry. Also compare an equal-speed line with the same-direction clock, adding H × d / 2, and simply repeating the previous same-direction duration from the starting extreme with no landmark. Check a longer clock using the median of the last three like passages. No fitting to the current endpoint.
4. After the return, test the T489C-style match of 0.25 and 0.50 across the turn where both heights occur on each pass. This is reconstruction and uses additional information. Report coverage and how the estimated centre differs between high and low turns. The forecast and reconstruction have different inputs.
5. Test the limitation imposed by a changing endpoint. Reaching d requires the excursion to cover at least 1 − d/2 of the last span. Score coverage, the time available after detection and error separately. Check whether the circular clock tends to be late for a short excursion and early for a long one. Use less than 90%, within 90–110% and more than 110% of previous span, as a retrospective diagnosis only.

## Decisions

- Primary question for each incoming rule is how often it gives a useful warning over **all** scored turns. Require at least 250 ms of warning and an estimate within 250 ms of the recorded turn. A missing or late trigger is a miss. This is a research tolerance chosen by Terra. Also check 125 and 500 ms error tolerances at the same warning. Count early triggers even when the time estimate fails.
- Give participants equal weight. Compare mean absolute errors on identical turns when all four marks were available with at least 250 ms warning. Separate highs and lows. Report person-level wins. Report the marker-free comparison on the same overall denominator. A reduction in error bought by skipping more turns must remain visible.
- Check whether 0.50 beats the other main locations, and whether it has a distinct advantage against 0.45 and 0.55. For the second question call an advantage distinct only if it exceeds one percentage point against both on the primary measure. Treat the finer scan as exploratory. Select a main location in f1 by the best average primary score using the same-direction circular rule. Report that frozen choice on f2 even if a different location wins there.
- Keep an audit of sample hashes and replay without data following the warning. Comparisons use the smoothed recorded signal itself. Overlapping turns share history and are not independent replications.

