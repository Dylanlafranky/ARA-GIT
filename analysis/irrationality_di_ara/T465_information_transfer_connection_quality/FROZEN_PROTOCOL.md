# T465 frozen protocol — historical demand × connection quality at rock failure

Frozen after inspecting source schemas and published measurement definitions, but before constructing T465 result values, model scores, landmarks or plots.

## Question

When the mechanical history of one rock specimen continues to accumulate, does an independently measured loss or reorganisation of its ability to transmit the same ultrasonic input locate the physical failure handover better than ordinary mechanical state or either side alone?

This tests the proposed ARA relation:

\[
\text{continuing historical demand }R_{AB}^{mech}
+
\text{connection response }C_Q
\longrightarrow
\text{loss of parent information-lock near failure}.
\]

It does not assume that rock failure, attenuation, acoustic energy or elapsed laboratory time is Time itself.

## Exact relational address

- **Parent identity:** one sandstone specimen during one continuous loading experiment.
- **Repeated child input:** one controlled ultrasonic S-wave interrogation, repeated approximately every ten seconds.
- **Connection-side child response:** the wave transmitted through the specimen after that input.
- **Connection array:** transmissivity/max amplitude `T`, full-wave energy `E_T`, coda energy `E_C`, cumulative coda velocity response `dv/v`, and inverse decorrelation `1-K`. Attenuation `1/Q` is supplementary because RF610 has no saved Q series.
- **Mechanical Phase A cut:** the ordered stress–strain history available up to each pulse.
- **Historical mechanical relation:** `R_AB_mech = S_mech - D_mech`, where `S_mech` is all chronological distance travelled in the development-scaled stress–strain plane and `D_mech` is direct displacement from the starting state.
- **Physical parent handover:** the pulse-aligned maximum differential stress. This is supplied by the mechanical experiment, not selected from ARA coordinates.
- **Child connection landmarks:** pre-failure maxima of `T`, `E_T`, `E_C`, cumulative `dv/v`, and the pre-failure minimum of `K`, following the source paper's physical definitions.
- **Parent Te-ARA display address:** loading start = 0 and physical failure = 2. Ridge 1 is the halfway traversal landmark only; it is not forced to be an event.

The data do not directly observe every microscopic bond. `C_Q` means repeatable pulse transmission through the current specimen network, not a literal inventory of all rock connections.

## Source split

The eight 4TU experiments are frozen as:

- **Development:** RF610 (0 MPa), RF613 (2.5 MPa), RF28 (5 MPa), RF23 (10 MPa), RF68 (20 MPa) and RF69 (40 MPa).
- **Untouched replicate holdouts:** RF614 (20 MPa) and RF615 (40 MPa), the second specimens available at those pressure levels.

This split supplies pressure breadth for fitting and same-pressure replication for testing. It does not establish low-pressure holdout transfer. Leave-one-specimen-out results across all eight are a declared sensitivity, not the frozen primary.

## Data construction

1. Load the pulse-aligned `strainnew`, `Stressnew`, `RF_energy`, `RF_energycoda` and maximum-amplitude files.
2. Align decorrelation and velocity response to pulse strain using the saved `strainC` coordinate. Do not extrapolate outside observed coverage.
3. Align attenuation using `strainQ`; keep it supplementary.
4. Reject non-finite or non-monotonic strain rows before modelling and record every loss.
5. Locate the physical handover at maximum saved stress.
6. Keep post-peak rows for visual event windows; use only rows up to and including failure for forecasts.

Stress and strain axes for `R_AB_mech` use fixed development medians of failure stress and failure strain. The holdouts never set these scales. At row `i`:

\[
S_i=\sum_{j\le i}\sqrt{(\Delta\epsilon_j/\epsilon_*)^2+(\Delta\sigma_j/\sigma_*)^2},
\qquad
D_i=\sqrt{((\epsilon_i-\epsilon_0)/\epsilon_*)^2+((\sigma_i-\sigma_0)/\sigma_*)^2},
\]

\[
R_{AB,i}^{mech}=S_i-D_i.
\]

Every connection child is also retained separately. A descriptive `C_Q` is the median of the five direction-aligned, within-specimen 5th–95th percentile coordinates on 0–2. It exists to show shared shape and is not used as a leakage-free forecast feature.

For forecasting, each acoustic channel is instead expressed relative to its first ten available observations. All global centring, scale and ridge coefficients are fitted on development specimens only.

## Frozen prediction target and models

For each pre-failure pulse, the supervised target is remaining fraction of the observed parent traversal:

\[
y_i = 1-i/i_{failure}.
\]

The target is used for retrospective evaluation only. No future pulse enters a feature.

Sample-balanced ridge models are fitted on development rows and applied unchanged to both holdouts:

1. **Elapsed-only control:** pulse count and confining pressure.
2. **Mechanical state:** elapsed control plus current stress, strain and trailing five-pulse slopes.
3. **State + historical relation:** mechanical state plus `R_AB_mech` and its trailing slope.
4. **State + connection array:** mechanical state plus the five current acoustic responses and trailing slopes.
5. **Additive:** mechanical state, `R_AB_mech` and connection array.
6. **Gated interaction:** additive features plus `R_AB_mech × connection-loss`.

The development-only ridge penalty is fixed at `lambda = 1`. Metrics are sample-balanced MAE and weighted out-of-sample R². Per-specimen MAE is mandatory.

## Chronology and robustness controls

- **Within-specimen circular-shift null:** circularly shift the whole connection array within each specimen, preserving its autocorrelation and mechanical history while breaking physical alignment. Use 1,000 deterministic replicates, refitting on shifted development data and evaluating shifted holdouts.
- **Time-reversal control:** reverse the connection array inside each specimen while mechanics remains chronological.
- **Single-child ablations:** report every connection channel separately so the composite cannot conceal disagreement.
- **Leave-one-specimen-out sensitivity:** refit the same models seven times for each test specimen; report sample-balanced summaries without promoting them above the frozen holdout.
- **Known-science crosswalk:** compare recovered landmarks with the paper's physical account of compaction, microfracture formation, attenuation and peak-stress failure.

## Frozen gates

Gates protect the claim but do not replace reading the displayed geometry.

1. At least four of five connection children turn before physical failure in each untouched holdout.
2. The gated interaction reduces sample-balanced holdout MAE by at least 5% versus mechanical state and does not lower weighted R².
3. The gated interaction improves MAE versus mechanical state in both RF614 and RF615 separately.
4. Its true chronological holdout MAE is below the central 95% of the 1,000 circular-shift null.
5. Chronological alignment outperforms time-reversed connection histories.
6. The additive or gated model improves the mechanical-state MAE in at least six of eight leave-one-specimen-out tests.

Interpretation:

- **0–1 gates:** source geometry is descriptive or already explained by ordinary state.
- **2–3 gates:** local connection-quality handover candidate.
- **4–5 gates:** transferable within-medium connection-quality relation.
- **6 gates:** strong within-source result requiring the passive Utah FORGE medium or another independent active-source archive.

## Claim boundary

A positive result would show that repeated information transfer through a connection network contains event-localising information that interacts with accumulated mechanical history. It would not prove that information is a substance, that `R_AB` is Time, that failure is universal at one ARA coordinate, or that every durable identity uses the same microscopic channel.

