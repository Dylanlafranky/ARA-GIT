# T470 chart contract

Every visual retains physical units or explicitly says `relative`, `retention`, `display` or `inferred`.

| ID | Question | Grain | Chart | Required encodings | Claim boundary |
|---|---|---|---|---|---|
| source_timeline | What was measured and in what order? | one diagnostic state | line | order x, cycle/state y, phase series | experiment architecture only |
| polarization_raw | Did the full input-output mapping degrade and recover? | current point x selected state | line | current density x, voltage y, state series | raw performance |
| eis_raw | Did transport/connection resistance expand and contract? | frequency point x selected state | line Nyquist | real Z x, -imag Z y, state series | raw impedance |
| cv_raw | Did catalyst-active response change? | voltage point x selected state | line | voltage x, current density y | proxy shape, not exact ECSA |
| lsv_raw | Did crossover change? | voltage point x selected state | line | voltage x, current density y | raw crossover response |
| physical_history | How do raw diagnostic summaries move through all states? | one state x metric | line | ordered state x, physical value y, metric series only when units match | no hidden normalization |
| connection_history | Where do P, Q_C, I_C and C_A disagree? | one state x component | line | ordered state x, 0-2 coordinate y, component series | display-normalized retention |
| recovery_arrows | Where do handovers move in the Connection plane? | pre/post point x child | line | Q_C x, I_C y, child series, pre/post label retained | arrows, not independent points |
| ddrr_flows | How much Repair, Replenishment, Degradation and Damage occurs? | one child x flow | grouped bar | child x, flow y, flow series | gross directional proxies |
| flow_plane | Does the child path occupy a coherent inward/outward plane? | one child | line plus scatter | J_out x, J_in y, chronological child | n=8 descriptive |
| rrdd_balance | Does net balance conceal gross turnover? | one child x measure | line | child x, J_in/J_out/balance y | balance is not the whole geometry |
| time_complement | How does inferred T_B relate to measured C_A? | one state x coordinate | line | state x, coordinate y, C_A/T_B series | exact complement by construction |
| historical_bridge | Is historical R_AB distinct from the complement? | one state x coordinate | line | state x, local/cumulative R_AB and T_B | separate scales if necessary |
| historical_plane | What path does the historical bridge trace against Connection? | one state | line | R_AB x, C_A y, chronological state | ordered descriptive geometry |
| chronology_null | Is flow-plane area unusual under child-order permutations? | permutation bin | bar/line | area bin x, count y, observed marker series | empirical rank only |
| transfer_nyquist | Does raw impedance geometry change in another stack? | frequency point x age | line | real Z x, -imag Z y, age series | independent source |
| transfer_retention | Does EIS Connection retention change across age and spatial cells? | cell/scan x age | line/bar | age x, retention y, cell/aggregate series | middle-layer transfer only |
| quality_table | Are sources and computed rows complete? | file/state/source | table | exact counts, missingness, checksum/role | audit only |

Palette roles are explicit and redundant with labels:

- support/Repair/Replenishment: green family;
- loss/Degradation/Damage: orange/red family;
- measured Connection: blue;
- inferred Time complement: purple;
- historical R_AB: grey/teal;
- raw diagnostic states: categorical palette with direct state names.

Every chart receives an adjacent paragraph explaining what is plotted, what changed, and what cannot be concluded.

