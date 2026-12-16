# T471 source selection

## Primary source — Bosch real gasoline-engine trajectories

**Record:** `boschresearch/Bosch-Engine-Datasets`, `gengine1`, CC BY-SA 4.0.

**Why selected:** 33 real gasoline-engine measurement trajectories sampled at 10 Hz contain an explicit fuel-cutoff input and eight downstream exhaust/thermal outputs. The authors provide a fixed 20-trajectory development split and 13-trajectory test split. The event label is independent of the downstream response, allowing exact onset/release alignment without outcome-selected handovers.

**Strength:** repeated, physically interpretable support interruption with untouched measurement trajectories and multiple downstream time scales.

**Boundary:** all columns are standardized to the development data. Speed and load are published inputs, and no torque or oil measurement is present. The defensible parent is therefore the combustion/exhaust subsystem under bench control, not an unconstrained whole engine.

**Canonical source:** https://github.com/boschresearch/Bosch-Engine-Datasets

## Transfer source — LiU-ICE real air-path fault benchmark

**Record:** Linköping University LiU-ICE benchmark training archive.

**Why selected:** the real engine-bench data contain physical intake-manifold leaks introduced around 120 s, with 20 Hz pressure, mass-flow, throttle, wastegate, injected-fuel and engine-speed channels. A matched no-fault WLTP record permits a direct alternate-branch comparison.

**Strength:** a physical connection breach rather than a fuel command; it tests whether the wider engine control network expresses the same general branch-propagation principle.

**Boundary:** the fault onset is described as approximate, the controller remains active, and the source does not provide torque or repair. It is not a like-for-like replication of Bosch fuel cutoff.

**Canonical source:** https://vehsys.gitlab-pages.liu.se/dx_benchmarks/liuice/liuice_index

## Physical-unit architecture crosswalk — U.S. EPA Honda L15B7

**Record:** supporting data for SAE 2018-01-0319, DOI `10.23719/1435430`.

**Why retained:** the official workbook records engine speed, inline torque, fuel flow, fuel-rail pressure, spark timing, coolant temperature, oil-sump temperature, intake/exhaust pressures and temperatures in physical units. It clarifies that oil and coolant belong to the engine's structural/thermal support layer while fuel and air participate in combustion input/conversion.

**Boundary:** workbook observations are steady-state or summarized high-load test points. They cannot provide event ordering and are not used in the timing model.

**Canonical source:** https://catalog.data.gov/dataset/supporting-data-for-stuhldreher-m-kargul-j-barba-d-mcdonald-j-et-al-2018-benchmarking-a-20

## Rejected shortcuts

- NASA C-MAPSS and N-CMAPSS are simulated; they are not used for this real-data calibration.
- Static engine maps cannot establish interruption chronology.
- Fault labels cannot substitute for raw sensor response.
- Engine speed controlled by a dynamometer cannot be treated automatically as a free parent outcome.

## Exact ARA architecture being tested

```text
                active combustion/exhaust parent P_C
                              ▲
                 C_A from fast + slow coherence
                              ▲
                historical R_AB event route
                              ▲
        fuel available → cutoff → fuel restored
          │                 │                 │
      fast gas children   opening        slow thermal memory
```

Oil belongs beside this as a structural support/connection-quality child in the complete engine, but it is unavailable chronologically in the primary record and is not invented.

