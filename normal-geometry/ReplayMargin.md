# When an aggregate ranking survives replay but its margin changes

The [13-bit replay](OwnCoverageCost.md) passed all four numerical gates and kept the original ranking of the two fitted models at equal storm weights. What if some storms count more? A change in weights too small to reverse either original ranking can reverse **both** replay rankings at once. These are adversarial weights on the same 164 synthetic training pairs. We did not retrain either model. The 13-bit reversal also survives [fixed fold totals](ReplayBalance.md).

## One channel at a time

For each whole pair i, let dᵢ be the squared schedule drift of the history contrast summed over registered sites for the both arm minus that for main. For normals sum squared vector lengths. For roughness sum squared scalar differences. The ordering of the two RMS scores is the sign of Σwᵢdᵢ because their positive denominator is shared. Apply one multiplier per pair in [1−r, 1+r] before normalizing.

The smallest radius reaching a tie is |Σdᵢ| / Σ|dᵢ| for mixed signs. Indeed, each term can change the sum toward zero by at most r|dᵢ|, and the adverse corner realizes every bound at once. A tie at baseline needs no perturbation. With nonzero contributions of just one sign, equality requires zero weight on all of them and positive weight on at least one zero term. Otherwise equality is impossible.

| Frost input | Normal tie radius | Roughness tie radius |
|---|---:|---:|
| Continuous target | 15.130% | 13.440% |
| 12 bits | 1.522% | 0.090% |
| 13 bits | 11.971% | 12.127% |
| 14 bits | 14.129% | 12.928% |
| 16 bits | 15.322% | 13.727% |

The 16-bit replay was slightly harder to reverse than the target on both channels. At every tested depth the channel-specific midpoint construction gave opposite signs in the target and replay. See the [plan](ReplayMarginPlan.md), [corner and scalar checks](replay_margin.py) and [witness scores](replay-margin.txt).

## One set of weights for both channels

Normalize each replay contribution vector by its positive sum, giving a and b. Write the multipliers as 1−ru with |uᵢ| ≤ 1. For both replay gaps to be nonpositive, both dot products with u must be at least 1/r. Any convex mixture of a and b must then have L1 norm at least 1/r. We minimize that norm at the endpoints and sign changes of the linear mixture. The reciprocal gives a lower bound on the radius.

For a separate feasibility check at a proposed dot-product level, maximize b·u while requiring a·u to reach the level. Start with the maximizing signs for b, then exchange coordinates in order of least loss in b per unit gain in a, allowing a fractional last exchange. This is optimal because any more expensive exchange can be replaced by a cheaper available one. Bisection and direct feasible witnesses matched the lower bound within 10⁻⁸.

| Bits | Both replay gaps nonpositive | Example radius | Original N, R gaps | Replayed N, R gaps |
|---|---:|---:|---:|---:|
| 12 | 1.5225% | 7.4810% | +0.5925, +3.3615 | −0.4788, −3.4671 |
| 13 | 12.3665% | 12.9030% | +0.2235, +0.5149 | −0.0414, −0.2698 |
| 14 | 14.1796% | — | — | — |
| 16 | 15.3221% | — | — | — |

Gaps are both minus main in millionths of RMS normal chord and roughness respectively. At 14 and 16 bits the joint threshold exceeds the smaller original threshold. The uniform guarantee for the original signs ends there. We did not test every weighting outside it.

The first disjoint control gave zero total weight because an unused coordinate was also suppressed. We left coordinates with zero contributions to both scores at unit weight and repeated all checks. See the [joint plan](ReplayJointPlan.md), [solver](replay_joint.py) and [checked results](replay-joint-checked.txt). These small differences describe score sensitivity. Their visibility and the likelihood of these weight changes remain unknown.
