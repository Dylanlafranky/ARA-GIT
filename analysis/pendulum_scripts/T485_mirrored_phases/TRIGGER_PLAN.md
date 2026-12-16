# T485 · Does the weak link follow the arm that turned?

14 December 2026, Brisbane · Local development plan before the arm-2 and arm-3 comparisons. [T484](../T484_spherical_wave/README.md) explored the arm-1 result after its primary test. The same physical recordings have been seen before. No new apparatus data or blind replication is claimed.

Dylan asked for two half-waves joined at the centre. I will keep that as a separate [phase measurement](PHASE_PLAN.md). The present comparison keeps exactly the T484 forecast instant. A turn and our later recognition of that turn occur at different times.

## Fixed comparison

- **Who** — Each arm in turn supplies the timing. Both relationships 1–2 and 2–3 are measured at every trigger. With the middle arm both relationships touch the trigger.
- **When** — Reuse T483's running extrema, reversal of 0.02π radians, previous completed interval and 180-sample warmup. Issue from angles alone. Keep the final events even if their next full swing is incomplete, whenever the 80-sample target exists. Report missing tails.
- **What** — The [T484 pair points](../T484_spherical_wave/PLAN.md) are built from current angle and 20-sample trailing motion, one point for each link. Use the great-circle step from 20 samples earlier and its recorded elapsed time to continue at that angular speed for 80 ms. Compare with holding the issue point still. The target is the actual point 80 samples later. Score angular distance in degrees. Also keep T484's 80-sample history as a reference. No fitted coefficients.
- **Where** — Free runs 2 and 3 separately and pooled by event within trigger, as in T484. Free run 1, earlier used in model training, and driven triple 1 are additional comparisons. Never pool driven and free results.
- **Why** — If the observation moment selects a locally difficult wave, swapping the arm that has just turned may swap which relationship is hard to forecast.
- **How** — Let G be mean error holding still minus mean error continuing the arc. Positive means continuing helped. Within the same set of triggers compare D = G₂₃ − G₁₂. My prediction is D > 0 at arm 1 and D < 0 at arm 3 in **each** free test run. The stronger version requires the touching link to lose against holding and the other to win in all four cases. If a contrast shrinks without changing sign, report it as partial movement, never as a switch. The middle trigger has no nominated winning side. Retain raw angular errors so differences in scale are visible. Show descriptive 95% intervals on the pooled D for each trigger using 5,000 circular resamples of eight consecutive paired events within each recording, seed 485. Repeated events and overlapping triggers are dependent.

No retroactive replacement of the 80 ms T484 test. Use an exact replay of arm 1 as a numerical control. Save the new forecast values before reading future endpoints for scoring. These are local version records, with no independent timestamp.
