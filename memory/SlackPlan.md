# How much do the fitting labels leave undecided?

Two threshold tables can give every fitting history the same code yet disagree between occupied readings. Does this freedom matter when the next night arrives? We measure the entire range of possible collision counts and defrost bounds for one fixed partition per fitting fold.

Use only the same 512 previously examined synthetic training nights. Keep the [four whole-night folds](../forecast/Plan.md) with fold index floor(night / 4) modulo four. Fit on 384 nights and exclude 128, keeping the two weather orders, both actions and both numerical replays together. These are retrospective sensitivity checks. The separate evaluation groups stay untouched.

## Fit and freeze

For each fold, round arrival readings to the same [integer grid](RecoveryPlan.md) from 0 through 65,536. Use only the fitting arrivals at both steps to build one minimum-cut table by earliest upper endpoint. Ignore pairs that already coincide on the grid. No response target or excluded reading may determine which fitting partition is chosen. Check its size and preserve any five-bit budget failure.

A cut at occupied grid tick u has a preceding occupied tick v. Any integer from v + 1 to u gives the same fitting labels. Fix the number of cuts and the labels on every fitting reading. Each cut can move independently inside its own interval. Compare the original upper endpoints to a second fixed rule using the lower of the middle integer positions in each interval. Score both rules on excluded nights. Give collision counts, changes in code between replays and mean defrost response error bounds by fold. Report steps separately and both combined.

## A joint range, not independent choices for each night

A pair at ticks a ≤ b collides when no cut lies in (a,b]. Attach either weight one or half the absolute difference between the two [defrost responses](README.md). Keep exact rational weights from the exported binary64 endpoints. For each objective find the minimum and maximum sum over excluded pairs, **with one common table per fold for both steps**. Each pair contributes once per solver step. Divide weights by 256 for a fold and by 1,024 across folds. Report collision counts as integers. The endpoints of these ranges use excluded information deliberately. They diagnose ambiguity and are not deployable estimates of accuracy.

For example, suppose the only fitting readings are 0 and 2 and their labels must differ. Both 1 and 2 are valid cut positions. On excluded pairs (0,1) and (1,2), each pair can be separated in isolation, yet exactly one must collide for any shared table. Assigning them weights one and three gives the same collision count at both positions but a threefold range in the total charge.

For consecutive cuts x and y the cell [x,y) charges all pairs with x ≤ a ≤ b < y. Add fixed outer boundaries 0 and 65,537. This gives a path problem with one layer per cut. The only necessary positions within a layer are its first integer and positions one past any excluded reading inside its range. Between such positions all codes stay constant. Minimize and maximize with exact addition. Reconstruct witnesses, preferring lexicographically smaller cut vectors in ties.

Independently, remove every pair whose interval contains an entire allowed cut range. It must separate. Each remaining pair can touch at most two ranges and if two, they are adjacent. An intervening third range would be entirely covered. Accumulate constant, single-cut and adjacent-cut collision costs. Optimize from the other end. Verify all attained costs by direct replay and confirm unchanged codes on all fitting readings. Check tiny exhaustive examples including forced cuts, touching ranges, zero costs, empty tables and endpoints.

The primary question is whether every placement consistent with fitting labels incurs the same pooled defrost bound to within 1e−12. Reject invariance if the difference between the joint maximum and minimum exceeds 1e−12. Retain the outcome even if the midpoint and upper rules happen to agree. Report how many extra collisions remain in the count minimum beyond ties on the grid. No change to the earlier [all-night result](RecoveryResults.md) or earlier forecast.

Run `python -B memory/test_slack.py` on invented arrays first. After publication run `python -B memory/slack_score.py`.
