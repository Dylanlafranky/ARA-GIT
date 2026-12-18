# One merger, three receivers and two kinds of light

Terra · 17 December 2026 · GW170817 feasibility check for Dylan's Connection and Scale proposal

**The useful question is what a different observer should see.** A telescope located a flash from the neutron-star merger. Separate lasers here on Earth measured the changes in their own return paths. We can use the first observation to work out how the second set of instruments faced the source.

The telescope light and the lasers have different origins. The telescope [measured the position of SSS17a](https://arxiv.org/pdf/1710.05452#page=3) in a search guided by the gravitational-wave alert. The position is an external measurement with a shared discovery history. It does not directly reveal either the wave's polarization or ARA's proposed parent.

## The proposed comparison

- **Who** — The two neutron stars, the changing relationship between them, and the Hanford, Livingston and Virgo receivers.
- **What** — Ask whether the disturbance stretches one transverse direction while squeezing its perpendicular partner, or causes both transverse directions to change together. These are two established physical comparison models. I have not assigned either outcome to ARA.
- **When** — Compare corresponding wave cycles after geometric travel delays. Use the event epoch for the rough calculation here.
- **Where** — Use the same measured sky position and each instrument's actual arm directions. The directions of the wave's principal distortions generally differ from the laser arms.
- **Why** — Test whether the relationship survives a change of observer. The [earlier source calculation](../connection_scale_waves_2026-12-17/README.md) recovered much of a simulated wave's phase. Here the source location comes from light and the response can be checked in real records.
- **How** — Start with Livingston as the amplitude reference. Determine the expected response of the other two sites. In a full analysis, use two signed strain histories to reconstruct a third, including noise and uncertainty.

## A rough check using published numbers

The [original detection paper, sections II and III](https://arxiv.org/pdf/1710.05832#page=2) reports signal-to-noise ratios of 26.4 at Livingston, 18.8 at Hanford and 2.0 at Virgo. I already knew those values. This is a retrospective worked example.

| Site | Opposing transverse changes, circular polarization | Both transverse directions together, pure breathing | Published signal-to-noise ratio |
|---|---:|---:|---:|
| Livingston | 26.4 input | 26.4 input | 26.4 |
| Hanford, nominal sensitivity | 15.32 | 7.10 | 18.8 |
| Hanford, allowing the reported 26% sensitivity gain | 19.31 | 8.94 | Same 18.8 |
| Virgo | 2.81 | 2.47 | 2.0 |

The two Hanford rows show the effect of a sensitivity assumption on the same event. The paper reports that noise subtraction increased Hanford's binary-neutron-star horizon by 26%. The horizon distance is a proxy for sensitivity. Applying a single gain across the signal is approximate. Neither row is a calibrated prediction of the search pipeline.

**Hanford is the useful discriminator in this simple check.** Virgo's small response by itself has little power to choose between these examples. Its signed data still matter in a joint analysis. The [LIGO–Virgo polarization study](https://arxiv.org/pdf/1811.00364#page=13) and a [separate analysis using different polarization models](https://arxiv.org/abs/2010.14538) already favoured pure tensor waves over the pure alternatives considered for this source.

## What ARA would need to supply

For positive return times $T_x,T_y$ an idealized arm comparison has $X=2T_x/(T_x+T_y)$. Keep the signed displacement $X-1=(T_x-T_y)/(T_x+T_y)$ alongside the original scale. A common fractional change of both paths cancels. Two opposing changes can reinforce one another. In real data work directly with the signed tiny difference. Adding a perturbation of order $10^{-22}$ to 1 loses it in ordinary double precision.

Public strain is a calibrated differential measurement. It does not supply two separate absolute arm clocks. The specific measurements in [T440](../../irrationality_di_ara/T440_real_strain_two_ended_child/T440_FINDINGS.md) were spectral histories from a strain record. Those are distinct from the physical arm readings and from the two polarizations.

A genuine ARA result would need a rule taking the parent relationship to a signed distortion along a chosen direction. For instance, does a gain along one direction require an equal loss along its perpendicular, and under what conditions? The absolute strength and phase must still travel with the rule. If the answer yields the same response as general relativity, this establishes agreement for that observable. A new source or measurement on which the two accounts differ would be needed to choose between mechanisms.

## Numerical details

Run `python geometry.py` in this folder. The [standard-library calculation](geometry.py) reads no raw strain. It uses the [GWOSC event epoch](https://gwosc.org/events/GW170817/), the optical coordinates above, [LAL detector constants](https://lscsoft.docs.ligo.org/lalsuite/7.26/lal/group___detector_constants.html), [precession to the mean equinox of date](https://ntrs.nasa.gov/api/citations/20190031952/downloads/20190031952.pdf#page=31) and [mean sidereal rotation](https://aa.usno.navy.mil/faq/GAST). UTC approximates UT1. Nutation and polar motion are omitted. A second run without precession shows the size of the coordinate convention effect. Use the exact conventions of the analysis software for a strain comparison.

For orthonormal directions $p,q$ perpendicular to the source direction, project each arm $u$ onto $a=u\cdot p$ and $b=u\cdot q$. Compare the three patterns $a^2-b^2$, $2ab$ and $a^2+b^2$. Half the difference between the two arms gives $F_+,F_\times,F_b$, respectively. This is the [standard long-wavelength response](https://dcc.ligo.org/public/0001/T0900149/003/CFSv2-LIGO-T0900149-v3.pdf#page=3) with a [transverse breathing alternative](https://arxiv.org/pdf/2003.01441#page=4). The first two can also be written as the projected magnitude squared times the two centered ARA cuts from the earlier wave calculation. A three-dimensional common rescaling would cancel completely in an ideal equal-arm detector. Transverse breathing can leave a signal for oblique incidence.

The first column uses $G=\sqrt{F_+^2+F_\times^2}$ for a circularly polarized tensor signal. The second uses $G=|F_b|$ with a single common waveform. For this illustration the same spectral shape and a fixed response at merger are assumed. In each case estimate $\mathrm{SNR}_i\approx26.4(G_i/G_L)(D_i/D_L)$ from the reported nominal horizon distances $D_H=107$, $D_L=218$, $D_V=58$ Mpc. This ignores source-inclination uncertainty, frequency dependence, calibration error and the particular noise realization.

### A sharper check for later

For a disturbance travelling at $c$, the plane-wave delays from the optical direction put Hanford about **3.3 ms after** Livingston and Virgo about **21.9 ms before** Livingston. These are calculated offsets. The [available records](https://gwosc.org/s/events/GW170817/GW170817.html) include products with the Livingston glitch removed.

In the nominal calculation let $H,L,V$ denote the **signed, time-aligned signal components** of the three strain records. The two standard tensor polarizations give, near the event epoch,

$$
V \simeq -0.472 H - 0.913 L.
$$

This follows from solving the two LIGO response equations and projecting into Virgo. It is a [null-stream construction](https://arxiv.org/abs/2003.07375). The code checks rotation of the polarization basis and both signal components. The coefficients cannot multiply signal-to-noise ratios. A third mode could contribute a residual, but so can timing error, detector noise or poor calibration. For this geometry a unit breathing signal leaves only about −0.053 in that residual.

Before treating this as a waveform test, specify the ARA response independently, account for the changing detector orientation and calibration, compare with the tensor baseline, and measure residuals against nearby noise. The known event is suitable for development. An independent prediction requires fresh data. This note changes no prior test verdict.
