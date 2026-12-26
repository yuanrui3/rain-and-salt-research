# How much future motion must an archive support?

The [terminal observation](ShadedWindow.md) permits no further updates. The [unrestricted calculation](ShadedContinuation.md) permits any shared continuation. Between them, let the decoder ask about any sequence of at most h additional unit changes, each +1 or −1 followed by clipping. The sequence is specified at query time. The answer is the signed difference of two final table values.

## Group adjacent states by their future responses

This is a specialization of [Moore’s partition argument for sequential machines, Theorem 6](https://www.cs.cmu.edu/~cdm/resources/Moore1956-gedanken-experiments.pdf#page=18). Here the states are edges and a collapsed state. We count additional input steps, so the initial observation is at horizon zero.

An edge j is the ordered pair of states j+1 and j. A unit change translates the edge or collapses its endpoints together at a boundary. A collapsed edge stays collapsed. Initially group edges by their observed difference F(j+1) − F(j), reserving label zero for a zero answer. Put a permanent zero just outside the range on each side.

At every refinement give equal labels to equal triples of left, current and right labels. Reserve zero for the all-zero triple. Two edges now agree exactly when all their answers through the next horizon agree. The current component covers the previous queries, while the neighbors cover queries beginning with a negative or positive step. This proves the rule by induction. The numeric identifiers only encode equality and the distinguished zero.

Use this label sequence instead of the difference sequence in the [block count](ShadedWindow.md). Each history either collapses an input edge or maps it to an output edge. A differing label thus witnesses a query that distinguishes two histories. Conversely, if every label agrees, each longer contrast agrees by summing adjacent responses to the same continuation.

Monotone shifts alone can miss a distinction. For F = (0,1,1,1,2,2,2), edges 0 and 3 both give one at rest and zero after one or two steps in either fixed direction. A negative step followed by a positive one collapses edge 0 and restores edge 3. The responses are zero and one.

## A finite upper bound

For a nonconstant table, horizon N − 1 already gives the unrestricted count. Every edge can reach a nonzero difference by moving in one direction. For j < k, let r be the last nonzero difference. If j ≤ r, translate j to r. The other edge moves beyond r or collapses. If j > r, translate k to the first nonzero difference. The other edge moves below it or collapses. Either way the two answers differ within N − 1 steps. The bound is sharp when only the first edge is nonzero, because the last edge cannot reveal a difference earlier.

Run `python contact/test_horizon.py`. It checks [the refinement](horizon.py) against full continuation tables for every horizon through N on 1,092 invented ternary tables with N from 0 to 5, and checks the reversal example above. A step is a change in code units. There is no assumed conversion to seconds or weather.


A second check uses [distances between edge pairs](horizon_distance.py). Start with all pairs whose current outputs disagree. Search backward from them, adding any pair that can move to an already discovered pair by a common unit step. Breadth-first search gives the shortest distinguishing continuation for each pair. The greatest distance is the first horizon at which all classes are distinct. This is also the first full history count. If any two edges still share a class, or an edge shares the collapsed class, the one-position words alone give fewer than N distinct nonzero words. No longer word can exceed its maximum to offset the loss.

The [calibration protocol](HorizonPlan.md) fixes the two milestones before evaluation.

## Calibration results

The [primary test](HorizonResults.md) missed its threshold. With eight-bit roughness, six of 16 neural sites required 23 bits by horizon one. Nine were needed. The analytic control also gave six and the rounded base gave zero. At twelve-bit precision, 15 neural sites met that threshold, including the 14 already there [at horizon zero](ShadedResults.md).

Requiring the full bit width can precede distinguishing every history class. At eight-bit neural sites the median first horizon needing 23 bits was 3.5, while the median first horizon reaching all 5,559,681 classes was 31. These medians summarize integer milestones across sites. The bit width changes as soon as the count exceeds 4,194,304.

The [report check](horizon_report_check.py) recomputes the one-step counts with explicit responses to three queries (no step, −1 and +1), then checks all six summaries against the horizon profiles. This verifies the one-step decision separately from the refinement algorithm. The summaries reuse the profiles.
