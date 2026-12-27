# Can both rankings reverse while every fold keeps its weight?

Yes, for these synthetic predictions. In the [13-bit replay](ReplayMargin.md), one set of storm weights within **12.904%** of equal weights reversed the model ranking for both normal and roughness drift. Both original rankings survived. The weights averaged one in each of the four existing folds, which contained 45, 42, 39 and 38 pairs. The reversal also survived fixing all 62 pairs that contributed exactly zero to every comparison.

These sums are unusually close. With fixed fold totals and all weights adjustable, the original gaps were +0.225 and +0.522 millionths, versus −0.041 and −0.270 after replay. The scores are both minus main in RMS normal chord and roughness. No visual threshold was tested. With the same weights, [rounding frost alone](ReplaySource.md) reproduced both reversals.

## Why balancing can cost nothing

Write the weights as 1−ru. Fixing a fold's total means that its entries of u sum to zero. Each entry lies between −1 and 1. For any contribution vector x, we can subtract its fold median without changing the dot product with u. Thus the maximum possible dot product within the fold is at most the sum of absolute deviations from that median. Assign +1 to the upper half and −1 to the lower half, leaving the middle at zero for odd sizes. This attains the bound.

For a joint reversal, take convex mixtures of the two replay contribution vectors after normalizing each by its positive total. Sum the fold bounds and minimize over the mixing coefficient. The order within a fold changes only at pairwise crossings, so testing the endpoints and those crossings suffices. The reciprocal of this minimum bounds the required radius from below. To check attainability at an interior minimum we mix maximizing directions from either side until both dot products agree. At an endpoint we use the adjacent direction. The measured feasibility and support residuals were below 10⁻⁸ throughout. Small controls also enumerated balanced directions with entries −1, 0 or +1.

| Frost bits | No balance, global balance or four fixed totals | Fixed totals and neutral weights fixed |
|---|---:|---:|
| 12 | 1.522470% | 1.522470% |
| 13 | 12.366504% | 12.366510% |
| 14 | 14.179634% | 14.189157% |
| 16 | 15.322104% | 15.322902% |

Entries give the smallest radius making both replay gaps nonpositive. The first three constraints agreed at the precision shown. For a given mixture the unrestricted maximum can survive balancing whenever, in every fold, the absolute difference between positive and negative counts is no larger than the number of zero entries. Zeros can absorb the imbalance. This test at one mixture alone cannot establish equality of the minima. We repeated the optimization under each constraint.

## Fixing the zeros

We fixed a pair's multiplier at one if its two continuous and eight replay contributions were all exactly zero. There were 17, 23, 12 and 10 such pairs in the four folds. We kept them in the RMS denominator. At the unconstrained 13-bit minimizing mixture, the fourth fold had a sign imbalance of three with eleven zeros. Only one of those zeros remained available after fixing the neutral pairs. Reoptimizing slightly increased the required radius.

With neutral weights fixed the original individual thresholds were 15.1324% and 13.4397%. At 12 and 13 bits, a common perturbation below both thresholds still reversed both replay rankings. At 14 and 16 bits the replay threshold exceeded the smaller original threshold. We make no claim of impossibility beyond the range in which both original rankings are guaranteed.

* [Balance plan](ReplayBalancePlan.md), [solver and controls](replay_balance.py), [gaps and residuals](replay-balance-residuals.txt).
* [Neutral-pair plan](ReplayNullPlan.md), [sign and median checks](replay_null.py), [fold counts and results](replay-null-final.txt).

The sign checks use rational arithmetic on the supplied binary64 contributions at the unconstrained minimizing mixture. The remaining optimization uses floating point. We checked support losses to 10⁻¹² and display negative roundoff as zero. These adversarial perturbations of previously inspected scores do not estimate how often either ranking would change on new weather.
