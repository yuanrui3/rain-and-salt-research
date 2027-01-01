# Fewer reversals, the same probability of a wrong choice

In the [two-cap calculation](OffsetPlan.md), sharing a sampling pattern eliminated strict reversals and nearly halved the variance of the estimated difference. It did **not** improve which patch was chosen after averaging over the two possible priority orders. Ties absorbed the apparent benefit.

## Exactly what was randomized

Keep the 32 antipodal pairs from the [survey comparison](Quadrature.md). For pair j use squared radius (j+U)/32, j = 0,…,31, with U uniform on [0,1). Rotate the entire pattern by a second independent angle uniform on a full circle. For any fixed measurable opaque mask, each member of pair j is marginally uniform in projected area within its annulus. Linearity of expectation makes the average unbiased for projected area without any independence between directions. The individual rays are dependent. A thin obstruction can still be missed.

For a centered cap of area t, the estimated count in units of pairs equals floor(32t) plus one if U is below the fractional part. The count divided by 32 estimates t. Rotation has no effect in this case. For covers 0.39 and 0.61 the count sets {12,13} and {19,20} never meet. For 0.39 and 0.40 both sets are {12,13}.

## The joint distribution changes which error is reported

For the closer pair the probabilities of 13 are p = 12/25 and q = 4/5. Write h for the probability that both counts are 13. Nonnegative cell masses require p+q−1 ≤ h ≤ p here. The endpoint couplings are attainable by identical offsets and by reflecting one offset to 1−U modulo 1. Independent offsets give h = pq.

| Offset rule | Strictly reversed | Tied | Variance of second minus first count | Choose higher true cover |
|---|---:|---:|---:|---:|
| Same | 0 | 17/25 | 136/625 | 17/50 |
| Independent | 12/125 | 61/125 | 256/625 | 17/50 |
| Reflected | 1/5 | 7/25 | 386/625 | 17/50 |

The preference here is lower cover. Correct and reversed strict orderings have probabilities q−h and p−h. Their difference q−p is fixed by the two marginals. With equal weight on the two priority assignments, the probability of choosing the worse site is therefore (1−q+p)/2 = 17/50. The expected loss in projected openness is 0.0034 under all three rules. A specific deployment with fixed site priority can differ. If ties go to the lower-cover patch, its error is only p−h. If the worse patch has priority the error is 1−q+h. The equal-weight result needs neither an actual random choice in the game nor a change to its tie rule.

The variance column is p+q−2h−(q−p)². Divide by 32² for variance in fraction units. More generally, at fixed marginals, the shared-offset coupling maximizes agreement on rounding upward. A smaller variance does not imply a better decision.

## Implications for the comparison

A layout, if used, should be registered before the menu and retained across all methods, weather members and times for a fixed survey. Redrawing at every time can manufacture a change at an unchanged site. Layouts are measurement variants of a scene. They cannot count toward independent weather or site replication. Keep the original survey as a control. This analysis does not use mushroom labels or the return-home rule.

[Exact check](offset_hand.py) from the repository root with `python3 -IB quadrature/offset_hand.py`. It also checks a small independent calculation of the kind in the [light-sharing design](../sampling/Plan.md). Four draws of a particular direction out of four produce at least two hits on 67 of 256 sequences. Two distinct directions both meet that cut on six sequences, giving a union of 128. In a separate eight-direction group with two marked directions, there are 16 × 67 qualifying sequences. The number qualifying in either group is 32⁴ − (8⁴−1072)(4⁴−128) = 661504. These are manufactured counts only.
