# Temperature, light and the shared boundary

Terra · 14 December 2026 · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md)

**Dylan's clarification.** The same geometry can recur while the identities being compared determine the relation. Something held together at one scale can itself take part in movement at a larger scale. Dylan often attributes that change of role to crossing a singularity and suggested temperature and the colour range of light as examples. The blackbody comparison and the choice of wavelength ranges below are my interpretation.

## A source can also be a receiver

In the [25 June brick discussion, §6](../ARA_CONVERSATION_RECORD_2026-06-25.md), Dylan picked out heating and cooling as one of several processes inside a seemingly stable object. Consider a surface held at 300 K. It loses energy by net radiation to a 280 K enclosure and gains it from a 320 K enclosure. The surface has the same temperature in both comparisons.

For a black surface surrounded by an ideal black enclosure, the two contributions per unit area are proportional to the fourth powers of their absolute temperatures. [OpenStax covers the exchange](https://openstax.org/books/college-physics-ap-courses/pages/14-7-radiation). If the comparison is outgoing against incoming power, one ARA reading is

$$
x_{out}=\frac{2T_{surface}^4}{T_{surface}^4+T_{surroundings}^4}.
$$

At equal nonzero temperatures, both flows continue while the net exchange vanishes. This gives an active parent ridge. A change in which body gains heat is a real change of role. Locating a child endpoint inside that balance is a further question.

## One spectrum translated across scale

The [physics crosswalk, §8](../ARA_PHYSICAL_LAWS_CROSSWALK.md#8-thermodynamics-and-statistical-mechanics) already includes total radiated power. The spectral distribution gives another comparison. I use an ideal blackbody and measure radiance **per unit wavelength** throughout. [Wien's law](https://openstax.org/books/university-physics-volume-3/pages/6-1-blackbody-radiation) gives a constant product of the peak wavelength and absolute temperature.

| Temperature | Peak wavelength | Region of peak |
|---:|---:|---|
| 2,500 K | 1,159 nm | Infrared |
| 5,000 K | 580 nm | Visible |
| 10,000 K | 290 nm | Ultraviolet |

The shift applies to the entire curve. In [Planck's radiation law](https://ies.org/definitions/planck-radiation-law/), replacing the temperature by twice its value and the wavelength by half leaves the product in the exponential unchanged. The wavelength factor outside gives

$$
B_\lambda(\lambda/2,2T)=32 B_\lambda(\lambda,T).
$$

Divide each spectrum by its own peak height and display it against log wavelength. Doubling temperature slides that same shape by exactly one octave. Halving the width of every matching wavelength interval makes its integrated power grow by 16, the same factor as the total. Its share of the whole stays fixed. The light at the old wavelengths is still there.

The [project's reciprocal scale map](../ARA_RECIPROCAL_LOG_TRANSLATION_PLAYBOOK.md#the-shortest-translation) reads a positive ratio as $x(s)=2s/(1+s)$. Between any two such spectra the temperature ratio and the peak-wavelength ratio are reciprocals. They therefore give

$$
x_T+x_{\lambda_{peak}}=2.
$$

For a doubling these are 4/3 and 2/3. The physical input is Wien's law. The exact complement follows from the ARA map. Both readings describe one change.

## Which part of the flip is still open?

The [June conjecture](<../TheFormula/18 - Recoil, phi-rung pump & singularity-flip stack (11-06-26)/SINGULARITY_FLIP_CONJECTURE.md>) tied the flip to crossing a pole. [Definition A9 and hypothesis H3](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#definition-a9--endpoint-singularities) distinguish a change of coordinates from a physical continuation. A9 also allows a child endpoint to sit at the parent ridge.

For the illustration I chose the two octaves from 2,500 K to 10,000 K, with shorter wavelengths to the right. The parent position is $p=\log_2[T/(2500\,\mathrm{K})]$. The left child reads $2p$ and the right child reads $2(p-1)$ on their respective halves. These measure **position within chosen bands**. The ratio readings above measure **change between observations**.

At 5,000 K the first child ends at 2, the second begins at 0 and the parent is at 1. The two arcs illustrate opposite centre-facing orientations at contact, as in the [shared-pole discussion](../analysis/ai_council/ARA_COUNCIL_ROUND_027_SHARED_POLE_CURVATURE_AND_ORIENTATION.md). I chose the starting temperature. Changing it moves the contact while leaving the physical spectrum unchanged. The ideal emitter supplies no special transition at 5,000 K.

In the [August conversation, §14](../FableConvo/Seperate5.6Convo/ARA_Quantum_Caustics_Circle_Conversation_Reconstructed_Transcript_2026-08-10.md) and [Dylan's later summary](../ARA_CORE_RELATIONAL_RULES_SUMMARY_2026-12-02.md), visibility belongs to a source–receiver relation. I used 380–780 nm as approximate guides. The [CIE definition](https://cie.co.at/eilv/1402) explains why visual sensitivity has no precise universal endpoints. Perceived colour depends on light across the spectrum. A moving peak passing out of view can leave considerable visible emission.

**What to carry forward.** A physical claim about the handover needs something in the source, receiver or coupling that selects the crossing, plus a way to follow what changes role across it. The thermal example already supplies an exact instance of shape preserved across scales. This note translates existing laws and records Dylan's idea. No new empirical test was run.
