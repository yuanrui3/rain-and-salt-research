# Matching the sites removes the apparent reversal

The [earlier comparison](ActionRisk.md) included cases drawn from different sites. For this post hoc check, we kept the phase, candidate sites and two possible levels identical across materials. We used equal priors and independent uniform errors of at most one code in either direction.

| Phase and candidate sites | Neural error, target only | Analytic error, target only | Neural error, full | Analytic error, full |
|---|---:|---:|---:|---:|
| 251, 159 and 161 | 1/6 | 1/6 | 8/14348907 | 0 |
| 142, 68 and 81 | 0 | 1/6 | 0 | 16/43046721 |
| 251, 190 and 192 | 0 | 1/6 | 0 | 128/129140163 |

No pair separated perfectly in both materials. For the first pair, two analytic calibration levels distinguish the states. For the other two pairs the neural target alone does so. With all readings each comparison therefore has a zero on one side. A predictor that identifies the state exactly knows its action effect. **A strict reversal is impossible here.** With the target alone the first pair ties and the other two retain a zero.

Across four actions per pair the full schedule gave 12 agreements for roughness and 12 for normal changes, with five agreements and seven loss ties for level. With the target alone there were four identification ties per channel. The other eight comparisons agreed for each material channel and split into two agreements and six loss ties for level.

For a diagnostic, suppress all information and keep the posterior at one half. Compare these squared losses to the identification ordering before suppression. The orders now disagree in four roughness and seven normal comparisons for the full schedule, and three and six respectively for the target alone. All level losses match across materials for a given pair and action. This diagnostic isolates effect magnitude. It does not measure performance with an actual sensor.

Selection matters. We chose cases ambiguous in at least one representation. None provides the harder matched test where both materials have positive but different identification errors. See the [plan](ActionMatchedPlan.md), [two forward evaluations](action_matched.py) and [full results](action-matched.txt). Counts list identification ties, loss ties among the remaining cases, reversals and agreements.

A [larger matched test](ActionPositive.md) examines positive errors on both sides.
