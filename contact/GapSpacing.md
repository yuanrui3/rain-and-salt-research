# Adding a probe can restore a common transcript

For the [three-response example](GapFamily.md), observing inputs 0 and 2 precludes a common transcript. Insert input 1 and the constant transcript (1, 1, 1) becomes possible. The identity world's errors are now +1, 0 and −1. Adding a measurement also added a transition on which the error was allowed to move.

At cap three we enumerated 816 triples of reachable functions. With unit error and a one-step change limit per reading, **37 triples gained a common transcript** between endpoint-only and dense probing. Another 61 lost one. With the change limit scaled to input distance, none gained a transcript and 64 lost one.

| Probed inputs | Pairwise, per reading | Joint, per reading | Joint, per unit distance |
|---|---:|---:|---:|
| 0, 3 | 623 | 610 | 650 |
| 0, 1, 3 | 611 | 604 | 611 |
| 0, 2, 3 | 611 | 604 | 611 |
| 0, 1, 2, 3 | 586 | 586 | 586 |

For a gain example the three tables are 0000, 0012 and 2222, written in input order. The dense transcript 1111 works. For a loss example use 0001, 0011 and 1233. The endpoint transcript 02 works, but at input 2 the codes span zero to three. No single reading lies within one of all three.

## Why consecutive inputs are special

Each clipped shift and floor division preserves monotonicity and changes an integer output by at most one per unit increase in input. So does their composition. If the candidate outputs span at most 2R at each probe, take the floor of the midpoint between the smallest and largest. Its error is at most R. When the input steps up by one, both extrema and the midpoint change by zero or one. The error relative to each candidate can therefore change by at most one. The same argument holds for reversals and repeated inputs. For D ≥ 1, pointwise compatibility suffices.

For D = 0, pairwise feasibility requires constant differences throughout the path. All candidates then follow one common trajectory shifted by constants. The midpoint construction follows that trajectory with a constant error relative to each candidate. Thus pairwise compatibility suffices in both cases.

When the allowed change equals the absolute input distance, the midpoint argument extends to larger jumps by inserting unit steps in the mathematical bound. On a monotone refinement, the distances add, so projecting any dense witness to the sparse probes preserves the change bound. The opposite need not hold. These are assumptions about allowed errors, without a physical timing model.

See the [protocol](GapSpacingPlan.md), [exhaustive check](gap_spacing.py) and [witnesses](gap-spacing.txt).
