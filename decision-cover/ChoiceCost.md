# How much of the forecast would have to change to pick another trip?

Suppose two trips can both return before sunset. For each trip we know which forecast members predict a successful photo. We do not know whether failures come from the subject, light or line of sight. The [earlier diagnostic](FixedPrefix.md) needed those distinctions. This calculation needs only the success bits, weights, input groups and selector rules.

Use positive integer weights with total W. Choose the largest success probability strictly above one half, staying home otherwise. Break trip ties by a fixed priority. A change to one trip on one member costs that member's weight. Changing both trips on the same member costs twice the weight. Divide the total by W to report a cost from zero to two. This distance measures edits to a prediction table. It is neither a probability of changing plans nor a gain in realized utility.

## What is allowed to change?

Members with identical complete inputs up to the time of a photograph must agree for a deterministic predictor. Combine their weights within that trip and reject any conflicting bits. The two trips need not have the same groups. Treat edits across distinct groups and trips as independent. The minimum is exact under this freedom and a lower bound if the physical model imposes additional constraints.

For a desired winner, consider only turning its failures into successes and its rivals' successes into failures. Undoing any edits in the opposite directions preserves the win and reduces cost. For home, only reduce successes.

The [calculation](choice_cost.py) starts with the reachable cost zero and adds each eligible group weight once to every previously reachable cost. For each reachable winning score above one half, find the cheapest reduction on every rival that leaves it below that score, allowing equality only for a lower-priority rival. Minimize their sum plus the winner's cost. Use binary search on the decreasing sequence of rival scores, keeping equal rounded scores together. This enumerates subset sums and is meant for small inputs.

## A score alone is insufficient

Two equal-weight members both predict failure on the only trip. With distinct inputs, both must change for a strict win. If both predict success, either one can change to force a tie with home. That edit costs 1/2. With identical inputs the initial probability is still one, but forcing home costs one. The score and its margin do not identify the available edits.

## Precision of a transmitted score

Sum integer weights before converting the exact fraction once to binary64 with nearest-even rounding. When W ≤ 2⁵³, distinct success fractions differ by at least the largest binary64 spacing on [0,1]. At equality every fraction is representable. Home also keeps its correct order because a strict majority exceeds one half by at least 1/(2W), strictly more than half a spacing if W < 2⁵³.

At W = 2⁵³+1, give one successful group weight 2⁵²+1 and a failed group weight 2⁵². The exact fraction is just above one half but rounds to one half. The rounded selector stays home. It would require changing the failed group to win. This extreme case is an arithmetic test, without a claim about typical forecast weights.

A second example uses weights (1,1,2⁵⁵). The first trip succeeds on the first and last members. The second succeeds on all three. Both scores round to one. With the first trip winning ties, even removing its small success cannot give the second trip a win. The weight 2⁵⁵ alone still rounds to probability one. We initially expected a cost of one unit here. The exhaustive check showed the cost is 2⁵⁵ units.

## Checks

The [independent enumeration](test_choice_cost.py) tries every starting and ending assignment with a fixed priority, including all contiguous groupings per trip for one to four equal-weight members. It also checks weights (1,2,3) and (1,1,2⁵⁵). For the extreme weights, 26 of 324 constructed starting tables changed choice after rounding, while 170 changed at least one minimum cost. All other grids gave zero differences. These are exhaustive counts on those grids, without sampling or inference about player behavior.
