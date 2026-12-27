# Fixed marginal clocks still permit opposite conclusions

The [cyclic shifts](PatchClocks.md) missed the lowest possible mean difference by **258.4 depth/event pairs** in continuous replay. With ten-second steps the cyclic family attained both extremes. All comparisons keep each clock individually uniform.

| Solver | Minimum | Best cyclic minimum | Independent | Maximum |
|---|---:|---:|---:|---:|
| Continuous | −1,663.37 | −1,404.97 | 311.58 | 5,315.97 |
| Ten-second | −1,542.67 | −1,542.67 | 571.67 | 4,494.00 |

Each score subtracts the identical-depth control count from the decoded-depth count under the same clock pairing. Negative means fewer apparent flag disagreements after compression under asynchronous observation. The maximum in each row is attained by simultaneous observation. The cold control is identically zero. A [simultaneous shading check](PatchSilent.md) asks whether a differing flag implies different material bytes. Equality of optimum values does not imply a unique pairing.

## Why the bounds cover random pairings

Let D denote the matrix of count differences. For a lower bound, choose row and column values u and v satisfying uᵢ + vⱼ ≤ Dᵢⱼ everywhere. Every coupling with uniform marginals has expected difference at least (sum u + sum v)/60. A permutation pairing supported on equality entries attains this value. Reversing the inequalities certifies the maximum. One global coupling applies to every history.

The [independent test](test_patch_coupling.py) recomputes all matrix entries from crossing times, verifies each inequality and matched equality using integers, and checks the optimizer on all 5,040 permutations of the first seven offsets. These bounds describe sensitivity to pairing, without any estimated scheduler probabilities.

[Plan](PatchCouplingPlan.md) · [Assignment](patch_coupling.py) · [Certificates](patch-coupling.txt)

Headers give weather, step, direction, optimal sum, first best cyclic shift, cyclic sum, absolute gap and independent sum. Divide the first two sums and gap by 60 and the independent sum by 3,600. Each certificate lists paired column indices by row followed by the two potential vectors.
