# One reading can fit all six versions of a weather history

At a 1% relative allowance, one synthetic observation can agree with all six AB panels. A different observation can agree with all six BA panels. No observation can fit even one panel from each history. This holds with four lamps and with five. Each fit allows a single positive gain across the 16 sites and all lamps of that candidate.

The [pairwise result](RingOrder.md) ruled out cross-history overlap at this allowance. It left open whether all schedules and material sources within a history could explain the **same** observation.

| Lamps | First common reading for AB | First common reading for BA | First match across histories |
|---|---:|---:|---:|
| Four | 0.102046% | 0.468994% | 1.013055% |
| Five | 0.113153% | 0.515018% | 1.073353% |

The interval of allowances with the stated property starts at the larger of the first two thresholds, inclusive, and ends at the last threshold, exclusive. Displayed values are rounded. For both histories and both lamp sets the limiting pair was the one-step neural panel and the continuous reference panel. Across all 63 nonempty subsets of each six-panel family, none required a joint allowance more than 10⁻¹¹ above its largest pair allowance.

## Why checking pairs alone could fail

Write Xᵢₖ for positive brightness from panel i in coordinate k, gᵢ for log gain and e for the allowed relative error. A reading must belong to every panel's interval in each coordinate. Comparing each lower endpoint to every upper endpoint gives

    gⱼ ≥ gᵢ + wᵢⱼ − L,
    wᵢⱼ = max over k of log(Xᵢₖ / Xⱼₖ),
    L = log((1 + e)/(1 − e)).

Summing around a directed cycle requires its average edge weight to be at most L. This is also sufficient. Subtract L from each edge and let gⱼ be the maximum weight of a path ending at j, allowing a zero-length path from every vertex. With no positive cycle, removing repeated vertices cannot reduce the path weight. These maxima are finite and satisfy every inequality by appending an edge. Take each reading to be the largest adjusted lower endpoint.

Thus the required e is tanh of half the largest cycle mean. Pairs test cycles of length two. For the three invented panels (1,1,1), (2,1,1), (2,2,1), every pair has mean log(2)/2. Going from first to third to second to first has mean 2 log(2)/3. Checking the reverse cycle and loops gives no larger value. The required relative error rises from 17.1573% for pairs to 22.7024% for all three.

## Checks and scope

The [calculation](ring_joint.py) enumerates simple cycles, independently bisects the allowance by propagating gains in brightness units, then constructs a shared observation and checks every residual. It checks pair formulas, independent gain rescaling and identical signals at different gains. The [output](ring-joint.txt) gives excess counts by increasing subset size and all maximizing cycles for the complete groups. The [plan](RingJointPlan.md) follows inspection of pairwise results.

This is an existence statement for fixed synthetic signals. It does not say that every observation at 1% hides the schedule, or that real measurements distinguish weather order.

[Every subset of the registered grid](RingSubset.md) tests dependence on the choice of sites.
