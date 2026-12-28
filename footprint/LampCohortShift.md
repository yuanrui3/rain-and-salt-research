# The equal mixture is sensitive to small transfers of light

[Plan](LampCohortShiftPlan.md) · [Counts and witnesses](lamp-cohort-shift.txt) · [Sweep](lamp_cohort_shift.py) · [Direct and rational checks](test_lamp_cohort_shift.py)

The [equal mixture](LampCohort.md) gave the same reversal in all 201 material phases. At phase 83, shifting **0.1813% of total lamp weight** from lamp 7 to lamp 5 was enough to lose the reversal. The mean on the changing set still rose. The decrease on the retained sites reached our 10⁻¹² decision threshold.

We held total weight at one. Starting with 1/12 per lamp, we moved a fraction of one lamp’s weight to one other lamp. We checked every ordered pair of lamps and every point along each transfer. We applied the same weights to both orders at both times.

| Phases | Transfers tested | Reversal lost | Recovered by full transfer | Earliest donor → recipient | Fraction of donor | Fraction of total |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| All 201 | 26,532 | 9,550 | 0 | 7 → 5 | 0.02175310 | 0.00181276 |
| Phase 100 | 132 | 54 | 0 | 10 → 5 | 0.13029923 | 0.01085827 |

In every loss the retained-site decrease failed. The increase measured on the changing set survived every tested transfer. These counts describe a deliberate search of one synthetic experiment. They are neither failure rates under natural lighting nor bounds for changes involving multiple donors.

For a site with signed differences d₁ through d₁₂ between event orders, its contrast at transfer fraction f is

    |sum(d) + f (d_recipient − d_donor)| / 12.

Between consecutive zeros of these expressions, each mean change is affine in f. We followed the slopes, independently evaluated each interval boundary, checked the earliest crossings using exact fractions of the binary64 inputs, and replayed the mixtures by shading each order separately. The printed thresholds are rounded. A transfer at the rounded value can fall on either side of a decision boundary.

[A separate bound](LampCohortRadius.md) allows all weights to move together.
