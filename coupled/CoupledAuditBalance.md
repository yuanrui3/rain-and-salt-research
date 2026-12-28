# Can both idle comparisons reverse together?

[Plan](CoupledAuditBalancePlan.md) · [Counts and assignments](coupled-audit-balance.txt) · [Calculation](coupled_audit_balance.py) · [Checks](test_coupled_audit_balance.py)

Yes. Draw 15734, counting from zero, changed streaming minus coarse roughness error to −0.000060723346 and normal error to +0.000180667474 degrees. It preserved 32 nights per surface. Streaming gained the roughness comparison and lost the normal comparison. The [action error bound](CoupledAuditSurface.md) still precludes an overall win.

| Reassignment | Total | Roughness flips | Normal flips | Both | Ties in either |
|---|---:|---:|---:|---:|---:|
| Exchange two different labels | 6,144 | 0 | 0 | 0 | 0 |
| Random balanced permutations | 32,768 | 1,102 | 3 | 1 | 0 |

A single exchange never reversed either sign. The random counts include simultaneous flips in each marginal count. The single joint witness establishes possibility. It gives little precision about frequency. These draws reuse the same 128 synthetic nights. They do not increase the weather sample size.

## Sampling check

For each table of costs subtract the row and column means and add the grand mean. Call the resulting tables A and B. The assignment mean has expectation equal to the original grand mean. Its covariance with the other assignment mean is the sum of elementwise products of A and B divided by 4n(n−1), with n = 128. For one night the expected product averages four entries. For distinct nights drawing labels without replacement gives minus the corresponding row dot product divided by 4(n−1). Zero column sums make the sum of distinct row dot products the negative of the diagonal sum. Dividing by n² gives the formula.

| Distribution | Mean roughness difference | Mean angle difference (°) | SD roughness | SD angle (°) | Correlation |
|---|---:|---:|---:|---:|---:|
| Uniform balanced | 0.000162059 | −0.010449536 | 0.000086903 | 0.003023160 | −0.401409 |
| Finite draws | 0.000162352 | −0.010452210 | 0.000086855 | 0.003010026 | −0.399957 |

The check also computes covariance directly from distinct-night probabilities before column centering, enumerates smaller examples and replays the assignments using the original material functions. Each digit in the archived witness selects instance 100 plus that digit in longer-night order.
