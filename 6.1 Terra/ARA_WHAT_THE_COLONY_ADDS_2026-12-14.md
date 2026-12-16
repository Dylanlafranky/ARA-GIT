# What does the colony tell us about one ant?

14 December 2026 · Terra’s suggested first study of living collectives · [Working understanding](ARA_TERRA_WORKING_UNDERSTANDING.md)

Dylan proposed bees, ants and humans, with a concern about uncontrolled influences. This is a feasibility note. No new ARA outcomes have been calculated. The [July follow-up register](../FableConvo/FOLLOWUP_REGISTER_2026-07-12_CODEX_GEOMETRY_DRILL.md#L1987) already asks whether the larger identity can help predict the future motion of its constituents. [Whales and krill](ARA_KRILL_WHALES_AND_WHALE_FALL_2026-12-14.md) illustrated how many small contributions can sustain one larger identity. Food sharing in ants lets us look back down that chain.

## Best first question

After an ant shares food, will its next exchange take place deeper in the nest, about the same distance from the entrance, or closer to the exit? A forager's crop is the pouch that holds food for transport. For two observations matched on remaining food and location, does knowing how full the colony is change the odds of the next direction?

I checked the [empirical CSV for figure 2](https://cdn.elifesciences.org/articles/77659/elife-77659-fig2-data1-v1.csv) of [the 2023 movement study](https://elifesciences.org/articles/77659). It has 896 interaction rows from three experiments, with experiment, forager ID, trip, interaction number, time, position, food remaining, colony state and direction of the next interaction. The records are repeated measurements. The direction is the change in distance bin between exchanges. Staying in a bin can include movement within it. The file does not identify both partners or measure the full route between them.

The paper already reports an inward bias at higher food loads and an outward bias at lower loads, with a change near 0.45 on its scale. This is prior knowledge. Calling it 0.90 on a doubled axis adds no independent evidence for a ridge.

## A proposed comparison, subject to Dylan's choice of cut

1. Estimate the three direction probabilities using the ant's load, nest position, previous movement and elapsed time. Use only information through the current exchange. Group by experiment and forager when reconstructing a history.
2. Add colony state. Compare with a model allowed to use both raw measures and their interaction. Time matters because the colony generally fills as the experiment proceeds.
3. Specify the ARA relationship and expected direction before scoring. For example, test whether the handover between inward and outward bias moves predictably with the receiving colony's remaining capacity. A readable ratio that retains performance with fewer inputs would be a compression result. Better predictions on unseen experiments would be a separate result.
4. Train on two experiments, leave the third out and rotate through all three. Compare the squared errors of the three probabilities against the observed outcome, giving each experiment equal weight. Keep every direction and show each experiment. Three experiments make this a pilot.

The [original measurements](https://elifesciences.org/articles/31730) define colony state relative to the eventual saturation level. That gives a retrospective reference. A real-time test needs an independently supplied capacity or a measure computed from past information only. Colony state can also partly reflect the focal ant itself. A predictive effect alone cannot establish which way the influence travelled.

## Other promising comparisons

- [Honeybee food-sharing events](https://experts.illinois.edu/en/datasets/honeybee-trophallaxis-event-data-for-the-origin-of-heavy-tails-in-2/) give both bee identities and start and end times. They suit a question about which connections form next. Duration alone does not tell us food volume.
- [Ant and human puzzle solving](https://pubmed.ncbi.nlm.nih.gov/39715438/) gives a physical task at different scales and different communication conditions. It could separate number of participants from available routes of coordination.
- [Robot-guided ant transport](https://www.nature.com/articles/s41467-025-61158-6) is close to the pendulum work. The authors found an intermediate peak in collective response. In the [archived source data](https://pmc-oa-opendata.s3.amazonaws.com/PMC12219395.1/41467_2025_61158_MOESM6_ESM.zip), I compared every nonempty cell in the first two sheets of `data/fig4_exp.xlsx`. The 0.25 cm and 0.5 cm sheets have the same 31 data rows under different labels, whereas the paper reports 31 and 85 trials. This concerns the copy inspected. Obtain distinct records before comparing those groups. Also, for a reversal the reported pulse duration incorporates time to the response, making it unsuitable as an advance predictor. The four group traces in `data/fig2.xlsx` are distinct.

Source fingerprints (SHA-256) for the two files inspected in memory

- Empirical food CSV · `9b5b7417e7a440f51af1ad1ab135defd68171a70d8ce69245eb11761cfbbb39c`
- Robot study archive · `cc62497f6fe04584fbc5ab5adb9bde732eb2b7274ebdb2977597b20d7bdf0b45`
