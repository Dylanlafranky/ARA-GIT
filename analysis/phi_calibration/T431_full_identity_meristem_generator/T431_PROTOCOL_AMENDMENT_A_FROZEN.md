# T431 frozen protocol amendment A — qDII source definition

**Frozen:** 2026-08-25, after inspecting the 0 h file schema and before opening or scoring the 10 h holdout image.

The source-schema inspection confirmed that the image contains separate `DIIV` and `TagBFP` channels. The source authors define quantitative DII as

\[
qDII = \frac{DIIV}{TagBFP}
\]

and the auxin-facing field as

\[
Auxin = 1-qDII.
\]

Therefore, the phrase "sign-corrected DIIV channel" in the primary protocol is implemented as the source-defined, background-corrected `1 - DIIV/TagBFP` ratio, calculated only where the TagBFP reference mask is valid. This amendment removes nuclear-density/reference intensity from the measurement. It does not introduce an angle, primordium rank, Phi value, or outcome-dependent parameter.

All other frozen detector, generator, candidate, control and interpretation rules remain unchanged.
