# Two passes of the same ant

15 December 2026 · Dylan’s Di-ARA suggestion after [T486](../analysis/ants/T486_fullness/README.md) · [Reproduce from the CSV](verify_ant_passes_2026_12_15.py)

**Dylan's point.** We may have measured just one of the two diameters of a coupled system. Forager fullness and colony fullness are two readings. Comparing them gives one ARA. The next question is which second relationship travels with that one.

## One trip, four visits

In [experiment C, forager 291, trip 20](../analysis/ants/T486_fullness/elife-77659-fig2-data1-v1.csv#L886), look at the four exchanges in distance band 12. Smaller numbers mean closer to the entrance. Each arrow connects recorded exchange locations. We cannot see the intervening route.

| Exchange | Fullness x | Arrival y | Previous → current | Next band | What we see across the three exchanges |
|---|---:|---:|---|---:|---|
| 5 | 0.9654 | 0.9816 | 13 → 12 | 11 | Continues towards the entrance |
| 7 | 0.9690 | 1.0167 | 11 → 12 | 13 | Continues deeper into the nest |
| 10 | 0.9482 | 0.9940 | 13 → 12 | 13 | Turns back deeper |
| 12 | 0.9166 | 0.9680 | 13 → 12 | 10 | Continues towards the entrance |

The first two visits are an unusually clear mirror in the recorded bins. The forager was slightly less full than its colony on both occasions. The third visit matters just as much. It repeats the first approach and then goes the other way. Knowing how the ant arrived leaves the next handover open.

## My proposed second measurement

Keep Dylan's fullness comparison, with T486's orientation. I propose measuring the change in distance from the entrance alongside it.

- **x = 2F/(F+C)**. At 1, the ant and colony have equal fullness relative to their own references.
- **y = 2d_now/(d_previous + d_now)**. Above 1 the latest exchange was deeper, below 1 it was closer to the entrance. At 1 the distance is unchanged. The ant could still have moved.

This uses the [consecutive-magnitude construction](../DI_ARA_PERPENDICULAR_CROSS_RUNG_INFORMATION.md#L91). For the first two visits, x stays below 1 and y changes sides, giving **bA → Ba** in the [declared chart](../DI_ARA_PERPENDICULAR_CROSS_RUNG_INFORMATION.md#L65). These are two visits with another exchange between them. They do not trace a continuous orbit. The two coordinates can distinguish arrival histories by construction. [Definition A15](../ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md#L527) asks for evidence of persistent coupling before treating them as one parent. The perpendicular physical interpretation is open.

## How I found the examples

I used the [published source CSV](https://cdn.elifesciences.org/articles/77659/elife-77659-fig2-data1-v1.csv) already studied in T486. This is an exploratory check on seen data. I kept 150 trips with strictly increasing timestamps throughout and 585 exchanges with a predecessor. Of 186 within T486's 0.9–1.1 fullness band, 127 had arrived from another distance band. The other 59 stayed within their band. Their raw distances increased in 30 cases, decreased in 27 and were unchanged in two. Small changes can include measurement noise.

I paired exchanges from the same experiment, ant, trip and current band with opposite changes of band on arrival. Eight pairs shared 13 exchanges across four trips and three ants. Seven pairs had both fullness readings on the same side of 1. These pairs overlap. The search selected for opposite arrivals, so the examples cannot establish how reliably arrival predicts the future.

The closest pair by fullness was [ant 180, trip 18](../analysis/ants/T486_fullness/elife-77659-fig2-data1-v1.csv#L144) with x of 0.9645 and 0.9630. Its paths were 1 → 5 → 5 and 6 → 5 → 6. The table above shows the trip containing the second-closest pair because we can also see the later reversals. The script ranks pairs without using next locations, then prints those locations for inspection.

## What would distinguish a coupled parent?

The [original fitted models](../analysis/ants/T486_fullness/forecast.py#L73) already knew the previous change of band when available. Their fullness terms were added separately. The fixed direction rule used x alone. All T486 scores stand.

My proposed test is whether the **effect of relative fullness on the next movement changes with the approach**. Compare an additive model with the same model allowing (x−1)(y−1), then compare with ordinary distance changes and the raw fullness readings. Use the same observations, context and prediction target for each. A benefit from finer distance alone would establish the value of that measurement. A repeatable interaction on fresh trips would support the proposed coupling. Neither establishes a circular trajectory.

The full-trip time screen and the colony's eventual saturation reference are retrospective. For a live trial, use a capacity established in advance, only history available so far, and a separately observed trip end. A last listed row alone cannot tell us when the ant committed to leaving.
