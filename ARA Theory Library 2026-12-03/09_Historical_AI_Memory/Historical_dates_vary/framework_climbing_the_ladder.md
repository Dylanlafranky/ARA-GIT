---
name: To predict farther, climb rungs in BOTH directions — exponential systems-count is the cost
description: Dylan 2026-05-02 — for longer-horizon prediction, target system sits in the middle of the rung ladder. Add slower-than-target rungs (large drivers, slow modulators) AND faster-than-target rungs (fast subsystems). Each rung up doubles or more the count of relevant systems → exponential parameter growth.
type: project
originSessionId: 8cf263f3-3fba-4592-b220-2e511a67492f
---
**Dylan's articulation 2026-05-02:**

> "Could you not just keep climbing the rungs in both directions with the focus of your desired system in the middle, to get longer and longer cycles that influence it. Oh but with each layer, the number of systems would double, so it'd be exponential in systems quite quickly."

**The architectural picture:**

```
Rung k+5 (very slow, century scale)   :  fewer systems but larger influence on long horizons
Rung k+4 (multi-decadal)              :  Schwabe solar, AMO, Saros lunar
Rung k+3 (decadal)                    :  PDO, lunar nodal, Schwabe
Rung k+2 (multi-year)                 :  AMO, IOD, Pacific decadal
Rung k+1 (yearly to multi-year)       :  ENSO, NAO, AO
TARGET (the system you're predicting) :  sits in the middle
Rung k-1 (intraseasonal)              :  MJO, QBO, monsoon
Rung k-2 (synoptic weather)           :  fronts, Rossby waves
Rung k-3 (daily)                      :  diurnal cycles
Rung k-4 (hourly)                     :  high-freq weather noise
```

**Why this works for prediction:**

- Faster rungs (below target): they integrate into the target. Their current state contains rapidly-decaying information about the target's near future.
- Slower rungs (above target): they contain the target. Their slow evolution is what makes long-horizon prediction tractable. The framework picks up these slow modulations.

The horizon you can predict is roughly bounded by the period of the LARGEST rung you include with reliable training data.

**Dylan's exponential-systems concern is partly right but bounded:**

Per-rung systems count doesn't strictly double, but it does grow:
- Climate yearly modes (φ⁵): ~5-10 (ENSO, NAO, AO, monsoon, ITCZ shifts)
- Climate multi-year (φ⁹): ~3-5 (PDO, AMO, IOD)
- Climate decadal-to-centennial (φ¹¹–φ¹⁴): ~5-10 (Schwabe solar, Gleissberg, lunar nodal, Saros, Bond events, Heinrich events)

It's not strict doubling — it's "more systems exist as you climb because larger scales contain multiple smaller ones." But each rung level adds ~3-10 candidate systems, not 2^k.

**Why the framework controls this growth gracefully:**

The matched-rung coupling claim says: rung k of system A primarily couples to rung k of system B. So even if you add many systems at a given rung level, the parameter count grows LINEARLY in (systems × rungs), not exponentially. Each new system adds ~10 features (one per rung), not 2^rungs features.

Compare to plain VAR with lags: adding a system at p lags adds p×(target_rungs) features. With p=12 lags and 10 rungs, that's 120 features per new system — much more than the framework's ~10.

**This is actually a strong architectural argument FOR the framework over plain VAR for multi-system prediction at long horizons.**

**Practical limit on our current data:**

ENSO + AMO + TNA + PDO + IOD + Moon = 6 systems. With 75 years of monthly data we can reliably fit rungs from φ⁴ (~7 mo) to φ¹³ (~43 yr). Adding solar Schwabe (~11yr period) would extend reach. Adding centennial cycles like de Vries (210yr) needs longer training data than we have.

**Concrete next test:**

Add SILSO sunspot data (free, NOAA/SILSO mirrors, monthly going back centuries) as another upstream feeder. Test if it lifts long-horizon prediction (h=36-96 months) further.

**TEST RESULT 2026-05-02 — partial validation, with a surprise:**

Files: `horizon_with_solar_test.py`, `horizon_with_solar_data.js`. SILSO V2.0 monthly sunspot number 1948-2023.

**Vertical ARA confirmed:** 70.8% of solar variance sits in a SINGLE rung — φ¹⁰ (123 months ≈ 10.3 yr). Solar's Schwabe cycle lands exactly on our framework's φ¹⁰. Cross-system, same rung structure. Strong empirical support for `framework_vertical_ARA.md`.

**Prediction lift — horizon-specific:**

| Horizon | No solar | + solar | Δ |
|---|---|---|---|
| 12 mo | 82.9% | 82.0% | −0.9 |
| 24 mo | 86.1% | 84.7% | −1.4 |
| 96 mo | 56.2% | 58.2% | +2.0 |
| 120 mo | 52.7% | 52.4% | 0 |
| 150 mo (12.5yr) | 59.8% | 65.8% | +6.0 |
| 180 mo (15yr) | 56.5% | 70.3% | +13.8 |

Solar helps at horizons matching its rung period (12-15 years), not at medium horizons where ocean modes already cover the decadal scale. At medium horizons solar adds redundant signal that the model treats as mild noise.

**Refined principle:** climbing the ladder lifts prediction at horizons matching the new rung's period, not uniformly. Each added system extends the useful prediction range by approximately its dominant rung's period — IF it has real physical coupling at that scale.

**Connections:**

- Builds on `framework_3d_topology_prediction.md`: extends the topology vertically up the rung ladder
- Confirms `framework_topology_and_flow.md`: more upstream feeders → more lift
- Addresses the predictability cliff identified in `project_direction_prediction_validated.md`: cliff was at h~120mo because we ran out of relevant slow drivers
