# Can the same Galactic reference describe clocks inside it?

Terra, 17 December 2026 · Exploratory follow-up to Dylan's shared reference proposal

I wrote this after reading the earlier [quasar result](../README.md), pulsar paper summaries and the [catalogue documentation](https://github.com/thomasdonlon/Empirical_Model_MSP_Spindown_Accels), before retrieving the binary table or scoring these rules. The literature already reports that the field is asymmetric. This is a local record, without external registration. No new catalogue fitting is planned.

| Question | Choice |
|---|---|
| Who | The Milky Way, the Solar System barycentre and each binary pulsar system. The binary's orbital cycle serves as a clock. |
| What | Predict the signed difference in Galactic acceleration along the line from us to the binary. Compare against the catalogue estimate from the orbital period, with transverse-motion and orbital-decay contributions removed. |
| When | Use the published v3 binary-only catalogue as one snapshot. Use all finite orbital accelerations with positive reported errors, coordinates and positive curated distances. Keep individual misses. |
| Where | Take the Galactic centre direction as the first pole. Use the earlier sky diameter $x=1-\cos\theta$. Keep the relative separation $q=d/S$ as a second reading. Positive means acceleration apart along the sightline. |
| Why | Can an internal measurement use the scale and strength already used for the external sky? Uniformly shared acceleration cancels here. Only a difference between locations survives. |
| How | Keep $S=8.15$ kpc and the local circular speed $v=236$ km/s from the quasar comparison. Use $a_0=CS=v^2/S$. No renormalisation to Gaia or to a pulsar. |

## Prediction and comparisons

My first extension is a spherical field with constant circular speed. This extra physical assumption comes from me. Let $u=\cos\theta=1-x$ and $D^2=1+q^2-2qu$. The field scales inversely with distance from the centre. After subtracting our acceleration and projecting along the sightline,

$$
\frac{a_{\rm los}}{a_0}=\frac{u-q}{D^2}-u
   =\frac{q(2u^2-1-qu)}{D^2}.
$$

For a nearby object the leading term is $q\cos(2\theta)$. The sign reverses around 45° and 135° for small $q$. Score the full finite-distance expression. This is a consequence of the assumed field. A point mass with the same local acceleration instead gives $(u-q)/D^3-u$. A uniform shared acceleration gives zero. Also compare a constant set to the median of all the other targets for each row and a field with the same $C$ at every location, which gives $-q$.

My second extension follows the flat rotation curve in the Galactic plane and adds the independent vertical field in [Pathak and Bagchi, equations 15–16](https://arxiv.org/pdf/1712.06590#page=7), with the Sun in the plane. Also show the planar term alone. This introduces information about the disc that the original two numbers do not give. I expect the spherical extension to improve on zero and the disc extension to give smaller errors than the sphere, especially at absolute Galactic latitude of at least 30°. No extra fitted values. The local vertical formula is approximate far from the Sun.

For each comparison report median absolute error, how often each model beats zero in absolute error, sign agreement including the subset with absolute measured acceleration at least twice the quoted error, and counts within one and two quoted errors. For a useful first result ask for a smaller median absolute error than zero and than the leave-one-out median, and improvement over zero on more than half the targets. Report the hemisphere and latitude breakdowns as descriptive checks only. These are screening choices. Quote individual uncertainties as catalogue uncertainties only. Distance enters both prediction and correction. Check the effect of changing distance by a quoted error where possible. Do not interpret counts as independent significance tests.

This checks physical choices for carrying the same reference to another place in the Galaxy. Nothing in the 0–2 projection alone selects a Galactic force law. The question of whether Connection and Scale generate spacetime remains separate.
