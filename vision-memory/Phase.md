# The same six current observations can support opposite conclusions about history

In the original [binary sensor example](README.md), the recent-history rule left too many false alarms after clearance. We moved clearance within one second while keeping the same noisy sensor, the same scoring instants, and the same three obstructed and three clear labels. **At a 50% probability of copying the last sensor error, moving clearance across one intervening observation changed the recent rule from passing all three criteria to failing two.**

Clearance in (5, 5.5] seconds leaves two stale bits in the four observations used at 6 s. Clearance in (5.5, 6] leaves three. At 7 s, the corresponding counts are zero and one. At all other anchors the underlying bits agree. Couple the noise paths between the phases and even the six noisy current bits agree exactly. The difference is in what the history contains.

| Probability of copying the error | Early Brier | Late Brier | Early false positive | Late false positive | Misses in either phase |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.1352 | 0.1628 | 25.00% | 40.63% | 15.63% |
| 0.5 | 0.1760 | 0.1973 | 24.41% | 47.66% | 21.48% |
| 0.9 | 0.2250 | 0.2382 | 24.96% | 49.91% | 24.82% |
| 1 | 0.2401 | 0.2505 | 25.00% | 50.00% | 25.00% |
| Calibrated current, any setting | 0.1875 | 0.1875 | 25.00% | 25.00% | 25.00% |

The error process starts with a 1/4 chance of flipping a bit. Every half-second it copies the last **error indicator** with probability r or redraws it with probability 1−r. The marginal flip probability remains 1/4. Adjacent errors can agree even after a fresh draw. Their agreement probability is r + (1−r) × 5/8. A copied error inverts the new truth even if it just changed. This deliberately simple model says nothing about how real droplets move.

The [planned grid](PhasePlan.md) requires lower mean Brier loss and no increase in either missed obstructions or false positives in the first two clear seconds. The recent rule passes in the early phase at r = 0 and 1/2. Reversing the past also passes there. This experiment cannot attribute the pass to chronological order. See the [complete 96 rows](PhaseTable.md) for the other rules, an always-clear surface and a one-instant artifact. No anchored comparisons were fitted or selected from recordings.

## Could a missed interval reverse the late result?

This [follow-up](PhaseAuditPlan.md) was designed after seeing the grid. Each four-bit input has three links. Conditional on k copied links, the possible positions of those links are equally likely. For each metric the four conditional averages therefore give the coefficients of a cubic in Bernstein form. Its value is the weighted sum of the four columns with weights (1−r)³, 3r(1−r)², 3r²(1−r), r³. The weights are nonnegative and sum to one.

| Recent rule | k = 0 | k = 1 | k = 2 | k = 3 |
|---|---:|---:|---:|---:|
| Early loss | 1714/12675 | 1589/10140 | 4751/25350 | 487/2028 |
| Early false positives | 1/4 | 15/64 | 1/4 | 1/4 |
| Late false positives | 13/32 | 15/32 | 1/2 | 1/2 |
| Misses in either phase | 5/32 | 3/16 | 1/4 | 1/4 |

Every late false-positive coefficient is above 1/4, so **the recent rule fails in the late phase for every r**. Both early rate comparisons pass for every r. The early loss coefficients are strictly increasing. The derivative is three times a quadratic Bernstein average of their successive differences and is strictly positive. Loss crosses 3/16 once, at a copy probability strictly between 0.6078 and 0.6079. Early clearance passes only below that crossing. This bound describes the chosen synthetic sensor, rule and sampling scheme.

For offline evaluation, a last obstructed label at 5 s and a first clear label at 6 s do not identify which side of the intervening half-second sample cleared. Report that uncertainty and retain separately observed exposure times. A proposed real study still needs independently labeled glass, synchronized observations and whole-drive validation. No real openpilot predictions, safety effects or driving outcomes were assessed.

## Reproduce

Run `python3 -IB verify_phase.py` and `python3 -IB phase_audit.py` here. The [table check](verify_phase.py) requires exact agreement on all 96 rows. [The grid](phase.py) checks transition probabilities against a mixture of refresh schedules and the loss against a covariance calculation. [The independent calculation](phase_audit.py) enumerates four equiprobable symbols at every fresh draw and checks all eight recent-rule comparisons against the saved table. Aggregation uses linearity of expectation. Overlapping windows are dependent.
