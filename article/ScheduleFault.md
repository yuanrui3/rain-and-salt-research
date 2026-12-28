# How many wrong update choices undo a shading gain?

[Plan](ScheduleFaultPlan.md) · [Scores and witnesses](schedule-fault.txt) · [Calculation](schedule_fault.py) · [Independent checks](test_schedule_fault.py)

With the higher interaction weight, the [hindsight policy](ScheduleJoint.md) beat the uncorrected solver on both roughness and normal contrast error after **any single timing swap**. Changing the choices on storm pairs 30 and 7 together reversed the normal advantage. No deterministic policy for this correction could guarantee both gains against two arbitrary swaps.

A swap changes the scheduled update from early to late or vice versa for one pair, keeping the methods and the two histories together. We use all 164 inspected synthetic pairs. A win requires each mean error to fall by more than 10⁻⁹ in its own units. These are worst cases. There is no distribution of mistakes or observed player behavior.

## Hindsight policies on the original assignment

Active counts pairs where a swap affects at least one error gap. Single wins counts all 164 possible single swaps, including inactive pairs. The last two columns give the smallest number of adversarial swaps that suffice to defeat the archived policy and the best possible deterministic policy, respectively. Zero means there is no initial joint win. Fit names follow the [weight table](../penalties/objective.py).

| Fit | Limiting channel at zero | Active | Single wins | Archived | Best possible |
| --- | --- | ---: | ---: | ---: | ---: |
| endpoint | normal | 44 | 154 | 1 | 2 |
| history | normal | 50 | 163 | 1 | 1 |
| schedule | normal | 39 | 164 | 3 | 3 |
| both | normal | 48 | 164 | 2 | 2 |
| main | rough | 38 | 0 | 0 | 0 |
| scaled | normal | 40 | 0 | 0 | 0 |

The endpoint fit is the exception. Its original timing rule optimizes relative error with no substitutions. [A different rule](ScheduleFaultEdge.md) survives any one substitution.

## A simple optimality check for the original choices

For each shading channel choose the lower gap on every pair. Divide their sum by the sum of that channel’s coarse errors. The larger of these two separately optimized relative gaps is a lower bound for the best joint choice. The published policy reached this bound for every fit. The comparison uses exact fractions of the computed binary64 errors, including subtraction before summation. It does not remove rounding in those input errors. The same individual lower bounds hold for randomized choices scored in expectation.

## A limit on any policy

In one channel let mᵢ be the smaller of the two error gaps on pair i and dᵢ their absolute difference. Against any policy, an adversary can ensure that the k pairs with largest dᵢ all receive the worse timing. It spends a swap only when the policy chose the better one. The remaining gaps are at least their minima. Consequently the worst possible mean under up to k swaps is at least

    (sum of all mᵢ + sum of the k largest dᵢ) / 164.

Choosing every minimum attains this bound for that channel. If either channel reaches the failure boundary, a joint guarantee is impossible. The two worst attacks need not be the same because losing either channel suffices.

For a fixed policy the exact attack uses the largest positive changes from switching its decisions. A separate integer dynamic program reproduced the worst sums at every budget. For five fits the upper bound on the first defeating budget matched the attack on the archived policy. We checked the sixth separately.
