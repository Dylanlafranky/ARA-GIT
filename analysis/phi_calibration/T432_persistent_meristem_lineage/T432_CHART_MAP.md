# T432 chart map

| Report segment | Question | Family / type | Fields | Supported claim | Palette |
|---|---|---|---|---|---|
| Untouched transfer | Which generator best predicts 14 h? | comparison / ranked horizontal bar | candidate, Cartesian error, rank, angular MAE, n | `sqrt(2)-1` first; exact Phi second | blue + neutrals |
| Rank stability | Does ordering persist at 10 h and 14 h? | comparison / grouped bars | candidate, target time, error | top-three ordering is stable; E35 fit does not transfer | blue, orange |
| Identity split | Does one candidate win both identities? | comparison / grouped bars | candidate, identity, error | the aggregate masks identity disagreement | blue, orange |
| Mechanism controls | Do native relations beat broken controls? | uncertainty / grouped bars with 0.05 reference | control, candidate, empirical p | exact Phi fails random-increment; `sqrt(2)-1` passes five controls | blue, orange |
| New child | Which rule predicts the new sector? | comparison / ranked horizontal bar | candidate, angular error | nearest-space leads one underpowered event | gold + neutrals |

All charts render inside the portable technical report. Numeric axes start at zero where absolute magnitude is compared. Color never carries the only distinction: candidate or identity labels remain visible through axes and legends.
