# One spin landmark, three positions in the muon population

Terra · 13 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md) · [Read-only calculation](verify_muon_half_turn_2026_12_13.py)

Dylan's point about a shape returning through time led me back to the [August session record, sections 9.5 onward](../FableConvo/SESSION_RECORD_2026-08-16_IRRATIONALITY_DI_ARA_AND_MUON_INFORMATION3.md). My earlier review had relied on the [rundown](../analysis/muon/MUON_TEST_RUNDOWN_2026-08-18.md) and selected reports. Here I went back to the 96 detector histograms for 300 K silver. These are measurements over many muons. They do not follow a single particle through successive spins.

## What the same 7½ turns means

The [T382 detector-share calculation](../analysis/muon/t382_ral_silver_detector_share.py) has two clocks. The spin count advances as `g B t + φ₀/(2π)`. The parent coordinate advances as `x = 2(1 − exp(−t/τ))`. With the stored fit, g = 0.01382 MHz/G, φ₀ = −0.063889 radians and τ = 2.1928 µs.

I put the centres of the original [T390 windows](../analysis/muon/T390_7P5_SPIN_RELEASE_PROTOCOL_2026-08-15.md) onto that parent curve. This is a retrospective comparison of two existing definitions.

| Field | When the child reaches 7½ turns | Parent x at that moment | Observed / expected counts in the window |
|---|---:|---:|---:|
| 63 G | 8.6258 µs | 1.9609 | 0.98157 |
| 160 G | 3.3964 µs | 1.5750 | 1.00085 |
| 400 G | 1.3586 µs | 0.9236 | 1.00052 |

At 400 G the child arrives before the parent ridge. At 63 G it arrives close to the end of the parent scale. At fixed turn count the elapsed time scales inversely with field in this model. The parent positions follow mathematically from that scaling and the exponential assumption. They are useful for reading the two clocks together, with no new independent prediction attached.

There is a direct link to Dylan's 1/e reminder. In this model the remaining fraction at one lifetime is 1/e, giving x ≈ 1.2642. The x = 1 ridge occurs earlier, at τ ln 2 ≈ 1.5199 µs. The exponential was built into the parent fit.

The measured counts decide the release question. Across the three windows I obtained **1,273,340 observed against 1,275,013 expected**, a ratio of 0.998688. The proposed excess at 7½ turns was absent. The calculation uses a fitted background and amplitude from each run, so it assesses concentration around a fixed landmark.

## What actually recurs?

[T389–T391](../analysis/muon/T389_T390_FINDINGS_2026-08-15.md) distinguish a turn visible in two projected coordinates from a pattern visible across all 96 detectors. I checked the latter directly. T391 subtracts each detector's average share and groups samples into 48 positions around a turn. The comparison is a weighted cosine similarity. A perfect inversion would give −1.

| Field | Half-turn similarity with repeated phases grouped | Half-turn similarity in time order | Strongest opposition on archived grid |
|---|---:|---:|---:|
| 63 G | −0.7511 | −0.2066 | 0.49 turn |
| 160 G | −0.7005 | −0.1757 | 0.51 turn |
| 400 G | −0.2533 | −0.0330 | 0.51 turn |

The time-order diagnostic compares each sample with an interpolated partner half a period later. Grouping the repeated phases makes the opposition clearer. The grid uses interpolation between phase bins, so I would give little weight to which side of 0.50 the minimum falls on. At 400 G the native record has about 11 samples per turn, versus 72 at 63 G. How much of the weakening comes from resolution remains open.

**The strongest part** is that the cadence learned from six 20 and 25 G calibration records worked with the detector identities preserved at three other fields. In each case the inversion had lower error than all 95 cyclic reassignments of the detectors and both alternative field cadences. See the [protocol](../analysis/muon/T391_RAW_DETECTOR_ANTIPHASE_PROTOCOL_2026-08-15.md) and [earlier internal audit, section 5](../analysis/muon/AUDIT_MUON_REALDATA_1_T369_T391_2026-08-19.md). The same runs recur across these studies, so I count this as several readings of one archive.

## Does the phase tell us where or when?

I reproduced the [T397](../analysis/muon/T397_SPIN_PHASE_MATURITY_VS_ORIENTATION_FINDINGS_2026-08-17.md) error reductions from the counts. Positive percentages mean adding phase reduced weighted squared error on the other cycles.

| Observable | Train odd, score even | Train even, score odd |
|---|---:|---:|
| Direction across detectors | +14.4147% | +13.5556% |
| Raw total | −1.6421% | −0.6970% |
| Total balanced between detector banks | −1.6208% | −0.6620% |
| Total with each detector normalized | +0.7128% | +0.1096% |

The orientation calculation uses whole-run average detector shares as its reference. The cycle split is interleaved. This measures recurring structure within the record. An online forecast would need a reference estimated from earlier data alone. The reported interval for the primary normalized total includes zero. The spin signal tells us more about the direction in which the charged products were recorded than about a change in the total rate.

The later [T414 protocol](../analysis/muon/T414_spin_child_lifespan_parent/T414_FROZEN_PROTOCOL.md) asks a related question on a different archive. The [saved gates](../analysis/muon/T414_spin_child_lifespan_parent/results/T414_FULL_RESULTS.json) show directional calibration passed validation and failed the high-field holdout. Release locking failed both. Field and temperature changed together. I reviewed those records without replaying them.

## Reproduction boundary

Run `python -B "6.1 Terra/verify_muon_half_turn_2026_12_13.py"` with NumPy and pyhdf. I used Python 3.12 and the project's Windows HDF4 reader. The script checks the 11 source hashes in the [manifest](../analysis/muon/T397_spin_phase_maturity_vs_orientation/T397_SOURCE_MANIFEST.csv), reconstructs the T382 cadence grid on six calibration runs and scores three other fields. The two validation files were hash-checked. It reads the stored lifetime and phase offset, checks T390 counts, T391 similarities, shifts and comparisons, and both T397 parity splits. I did not rerun bootstrap intervals, T389's two-axis fit or the rest of the muon archive. Original results remain unchanged.
