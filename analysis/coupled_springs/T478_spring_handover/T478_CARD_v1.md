# T478 · A spring as a connection with its own cycle

14 December 2026, Brisbane · Dylan and Terra · Version 1 before implementation · Simulation and instrument calibration only

## Dylan's prior

> Hell yeah. I don't mind that test at all. Springs would be interesting because its energy stored already, so it'd probably be the amount of connections in the spring with the energy creating additional ones over the movement period, and then when the movement is re-introduced it'd be the breaking of those information energy connections.
>
> Thats my rough thoughts or hypothesis on it. Yes, let's do it.

Dylan selected **“Both, at different scales”** when asked about changing degree of connection and individual links switching on and off.

## Card presented before coding

- **Who** – Two masses, their connecting spring and smaller elastic links inside it.
- **What** – Track energy stored, links carrying load, and energy crossing each end separately.
- **When** – Follow a load–release cycle and predict the next turn from the present slice.
- **Where** – On the spring’s own cut, 0 is unloaded, 1 is halfway up its energy range, 2 is peak storage. Keep stretch and compression distinguishable.
- **Why** – Check whether storage and engaged links rise and fall together, and whether the same outside motion can hide a different inside.
- **How** – Compare a fixed spring with a spring whose smaller links take up slack. Stored energy alone won’t count as evidence that links appeared.

### Orientation chosen by Dylan

> Do 1 as its own cut, we can explore 2 if we need more relational information.

Option 1 was “Exact enough to test. Count loading in either stretch or compression”. Keep the relaxed-centre diameter in option 2 for a separate discussion. The sign of the extension remains a native label. The direction of travel on cut 1 means rising or falling stored energy. No second ARA cut is introduced.

## Operational translation by Terra

In the larger view the link between the two masses stores and returns energy. In a finer view, parts of that link may start and stop carrying load. Its first observable is stored elastic energy U in joules. Its fine observable is the number of distinct force-bearing elements N, measured separately from each element's force. Carry the total number of installed elements alongside N. Taking up slack can change N without changing what is installed.

In ordinary language, follow one load and release. Mark which small elements actually pull or push. Watch each neighbour's energy separately even at the top of the spring's cycle. Ask what an observer outside the spring could know about those elements.

The slack mechanism, strengths, timing rule, comparison with an effective spring and cutoffs below are Terra's modelling choices. A fixed elastic model has no mechanism for forming or breaking material bonds. Reversible unloading is an example of losing active participation. It cannot establish a literal change of bonds or an amount of information. These are forbidden substitutions. The result cannot settle the underlying microscopic proposal.

## Lineage

[July mechanical model](../../physics_ladder/ara_hidden_other_residual_test.py#L57) · [Rule 9](../../../ARA_decomposition_rules.md#L205) · [TE-ARA and named couplings](../../../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L327) · [The two cogs](<../../../6.1 Terra/ARA_THE_GEOMETRY_OF_SCALE_AND_CONNECTION_2026-12-14.md#L45>)

This is a fresh idealised system. July included a damper on one side. Here both attachments are conservative and the central spring starts loaded in the release examples. This isolates the handover before complicating the system.
