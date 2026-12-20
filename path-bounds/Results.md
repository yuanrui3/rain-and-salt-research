# Weaker cancellation survives every monotone path in the comparison

The two terms used to explain a change in frost can [exchange signs in a constructed example](Plan.md#synthetic-witness). Does that ambiguity undermine the [explanation based on two paths](../drift-terms/Results.md)?

**The explanation holds across all coordinatewise monotone paths for the same 164 synthetic storm pairs before coverage.** For the higher penalty, mean squared frost drift increased by 8.58 billionths. Even the most permissive bound puts the sum of the two squared terms at least 7.57 billionths lower. The cross term was negative under both penalties and rose by at least 16.15 billionths. Weaker cancellation is therefore necessary for the increase under every rule in this class.

[Protocol fixed before computing the intervals](https://github.com/yuanrui3/rain-and-salt-research/blob/1c4369e3dd44758b986c7918167a9d7170efa1d3/path-bounds/Plan.md) · [All intervals](results.txt)

## What the bounds cover

One term C weights changes in the physical contrast between weather histories. The other term S measures how shared motion passes through two different sensitivities. Their sum D is the observed drift in continuous frost. Each history can change thickness and rime in either order, together or interleaved, as long as neither coordinate reverses. The calculation permits a separate path for every prediction, which also covers any common rule.

Entries are higher minus lower mean squares or cross terms in units of 10⁻⁹. Interval endpoints round outward. The fixed total rounds to nearest. The endpoints of different columns need not occur together.

| Coverage | Pairs | C² | S² | C² + S² | 2CS | D² |
|---|---|---:|---:|---:|---:|---:|
| Open | All 164 | [−17.28, −15.10] | [5.98, 7.91] | [−10.92, −7.57] | [16.15, 19.50] | 8.58 |
| Open | Omit 30 | [−18.29, −16.20] | [−9.87, −8.14] | [−27.87, −24.63] | [7.14, 10.37] | −17.49 |
| Open | Only 30 | [148.32, 163.67] | [2588.09, 2623.74] | [2751.75, 2772.06] | [1485.87, 1506.18] | 4257.93 |
| Reference | All 164 | [−15.89, −14.51] | [33.70, 35.01] | [18.16, 20.14] | [13.18, 15.16] | 33.33 |
| Reference | Omit 30 | [−16.69, −15.37] | [0.59, 1.64] | [−15.81, −14.01] | [2.01, 3.81] | −12.00 |
| Reference | Only 30 | [114.28, 124.99] | [5430.27, 5473.25] | [5555.25, 5587.53] | [1834.21, 1866.49] | 7421.74 |

With reference coverage, the sum of squares increases for every permitted path. The cross term adds to that increase. Under either coverage choice, removing pair 30 from scoring reverses the overall result. The robustness to attribution rules leaves the sensitivity to that single storm intact.

These intervals concern the same fitted synthetic predictions. They are deterministic bounds conditional on the reconstructed inputs. They do not estimate uncertainty on future storms. They say nothing about the sign after [rounding to bytes](../offset-sweep/Results.md) or about perceived realism.

## Relation to earlier work

[Definition 3 in Lundstrom et al.](https://proceedings.mlr.press/v162/lundstrom22a/lundstrom22a.pdf#page=2) describes path attribution and coordinatewise monotonicity. [Sun and Sundararajan, Theorem 3.2 and the remark on p. 12](https://yisun.io/papers/attribution2.pdf#page=12) show how, for multilinear functions, path attributions can be represented by a mixture of variable orders whose weights depend on the endpoints. This is particularly close here. In coordinates z = s(x) and r, frost is the bilinear function 0.85 z r. A monotone thickness path induces a monotone z path, and the chain rule gives the same coordinate contributions.

Our calculation needs the sensitivities in the original thickness and rime coordinates. A stationary coordinate has zero contribution even when its sensitivity matters in the other history's contrast. We retain these sensitivities by continuity and handle saturation directly. We use the determinant of the two physical shifts to bound the change in their joint decomposition. The mixture representation by itself is established prior work.

## Verification

From the repository root run the following.

```sh
python -B path-bounds/synthetic.py
python -B path-bounds/test_envelope.py
python -B path-bounds/envelope.py
python -B path-bounds/audit.py
python -B path-bounds/test_table.py
```

The [scorer](envelope.py) takes the original floating point predictions and fixed coverage as inputs. After conversion to exact fractions it checks the determinant bound against all four coordinate orders using an independent smoothstep formula. Direct extrema agree with completing the square. The tests include swaps of both schedules and histories, the two original allocations, recovery of the earlier totals and recombination of the two disjoint subsets. The [table audit](audit.py) checks 90 intervals and rejects 270 single-field alterations. A [separate check](test_table.py) verifies all 54 displayed values and rejects 112 alterations to the table.
