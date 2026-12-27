# When each candidate has its own drift limit

For error radius one and limits of one or two codes, the [distance experiment](AnchorTravel.md) admits a shortcut. At each reading the two code values must differ by at most two. At each transition the change in their signed gap must be at most the sum of the two limits. These conditions suffice **if the limits agree across candidates before the last transition**. If the limits can differ earlier, the shortcut can fail.

## Why a single final disagreement is special

Through the shared prefix either rounding of the midpoint works, with the same rounding choice throughout. The [midpoint proof](GapPath.md) applies separately to each common limit. At the last transition, a gap change of at most two also permits either rounding. A change of four requires both limits to be two. A change of three with unequal limits joins opposite-sign gaps of magnitudes one and two. The even gap fixes both errors. At the odd gap one candidate has zero error and the other has error of magnitude one. Choose the rounding that gives zero error to the candidate with the tighter limit. Its error changes by one and the other's by two. If the odd gap comes first, use that rounding throughout the prefix. Both midpoint choices stay inside the code domain.

## Two edges can demand incompatible readings

Consider code strings (0,1,0) and (2,0,2), with respective limits (1,2) and (2,1). A common reading must start and end at one. The first candidate's error starts at +1 and can change by at most one on the first edge, so the middle reading must be at least one. The second candidate's error ends at −1 and can change by at most one on the last edge, so the middle reading must be at most zero. Both edges separately pass the gap tests. The [shortest conflicting window](GapWindow.md) can in fact be arbitrarily long.

| Readings | Assignments | Local tests pass | False positives | False positives with only final disagreement allowed |
|---|---:|---:|---:|---:|
| 2 | 324 | 310 | 0 | 0 |
| 3 | 11,664 | 10,710 | 8 | 0 |
| 4 | 419,904 | 369,954 | 528 | 0 |

The enumeration used codes 0 through 2. Each assignment specifies both ordered signals and both sequences of limits. Literal transcript intersections agreed with interval propagation throughout.

## General check

Intersect each candidate's allowable reading interval with the other and the code domain. Also intersect the two candidate increment intervals, centered on their respective changes with their own step limits. Reject any empty interval. For every earlier and later time, add the intervening increment intervals to the earlier reading interval. The result must intersect the later reading interval.

This suffices because forward propagation updates the lower endpoint by taking the maximum of the new local lower bound and the previous lower endpoint plus the minimum increment. The upper endpoint uses the corresponding minimum and maximum increment. Unrolling both recurrences gives all earlier endpoint constraints. If a lower and upper bound cross, their common suffix of increments can only have reduced that conflict. Removing the suffix exposes a violation between their starting times. Integer interval addition has no holes. This yields the same linear-time check as [joint propagation](GapFamily.md), using individual step limits.

See the [plan](GapUnequalPlan.md), [interval and literal checks](gap_unequal.py) and [full counts](gap-unequal.txt).
