# G1 · Transfer of the Mars shape check

17 December 2026 Brisbane · Written after the Mars Express diagnosis and before requesting the MAVEN vectors.

The July velocity-only inference gave a consistent positive Mars range error. Supplying the true positions to the approximate external quadrupole model explained much of that error afterwards. For the next check supply only the **inferred** position vector from the velocity cut, the central velocity, the date and the external quadrupole $J_2 R_{\rm ref}^2$ and pole. This last input is planet-specific and carries a physical scale.

Use MAVEN around Mars from 1 June through 2 June 2016 TDB, 10 s steps, both directions across 2.50 m/s². Use the first sample on the new side. Use the five-point method from [the turn test](TURN_PLAN.md) and the same velocity thresholds. Only the local derivative window is required here. Record skipped crossings. Compare inferred distance with the stored range after predicting.

Take the one-step local bias $b=(S_{\rm simulated}/r_{\rm input})-1$ and exponent shift $q=p_{\rm simulated}-2$ from [the shape calculation](shape.py) using the inferred start for the input. The mass multiplier cancels. Correct $S$ to $S/(1+b)$ and report $p-q$. The primary prediction is that median absolute distance error declines and the correction improves a majority of eligible passes. Report both directions separately as well as pooled. A comparison with an exponent of 2 is a diagnostic for the assumed spherical part of the field. Keep all misses. No changes to the planet constants, time window or model after seeing the scores.

This tests transfer to a different reconstructed orbit of the same planet. It tests an imported gravity correction. It is outside the original G1 score.
