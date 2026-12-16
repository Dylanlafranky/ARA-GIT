# T462 chart contract

| Section | Question | Family / type | Main fields | Supported reading |
|---|---|---|---|---|
| Relational address | What exactly is parent, child, ridge, and handover? | Trend / highlighted line | physical time, `P_size`, child boundaries | Shows the scale relation without implying the ridge was directly observed inside the interval. |
| Coverage | How many cells actually cross the frozen ridge? | Comparison / bar | cohort, eligible, total | Makes selection and missing crossings visible. |
| Child phase | Where inside the child cycle does the parent ridge occur? | Distribution / histogram | child phase, cohort | Distinguishes handover clustering from midpoint or broad spread. |
| Circular geometry | Is there any stable phase, and is it the handover phase? | Relationship / scatter | mean phase x/y projection, concentration | Separates generic phase consistency from handover-specific alignment. |
| Null comparison | Is observed alignment unusual under broken pairing? | Uncertainty / interval comparison | observed statistic, null quantiles | Tests alignment while preserving cycle schedules. |
| Distortion | Does offset vary with local cycle length or parent slope? | Relationship / scatter | signed offset, interval hours, ridge slope | Shows gradient distortion without treating landmarks as exact laws. |
| Individual examples | What does the geometry look like in actual cells? | Trend / small multiples | time, `P_size`, ridge, boundaries | Lets the user inspect how population results arise. |
| Rpl sensitivity | Does another parent-state witness show the same local phase? | Distribution / comparison | `P_Rpl` phase, size phase | Same-platform sensitivity only. |

Palette policy: hard two-root cap within each chart, with neutrals for references. Multi-cohort charts may use three approved roots because cohort identity is the comparison.
