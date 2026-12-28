# Seventeen endpoint policies survive any single timing swap

[Original search plan](ScheduleFaultEdgePlan.md) · [First search](schedule-fault-edge.txt) · [Follow-up plan](ScheduleFaultCheckPlan.md) · [Independent search](schedule-fault-check.txt) · [Checks](test_schedule_fault_checked.py)

Only 44 of the 164 decisions affect either shading error for this fit. We fixed the remaining 120 to early. Of the 2⁴⁴ possible patterns on those 44 pairs, **17** keep both mean gaps below −10⁻⁹ through any one timing swap. The [single-channel bound](ScheduleFault.md) rules out a guarantee against two. This counts choices on synthetic cases after seeing their errors. It gives no model of how an actual controller would choose.

The lexicographically first successful pattern, taking early before late, updates late on these zero-based pair indices.

    7, 20, 22, 24, 36, 47, 72, 80, 81, 86, 88, 89, 91, 111, 124, 125, 131, 138, 151

Its worst roughness gap was −4.115082 × 10⁻⁸ and its worst normal gap was −9.359110 × 10⁻⁹. Both remain numerical comparisons of material contrasts.

## Two ways to count

The [first search](schedule_fault_edge.py) assigned pairs in descending order of their largest channel change. For either channel an unfinished policy costs at least the assigned sum plus the minima on unfinished pairs. To include one possible fault, add the largest available adverse change on an assigned pair or the largest absolute difference on an unfinished pair, whichever is greater. The adversary can force either one. When this lower bound fails, all completions fail. This search finished after 235 nodes.

An independent search that tried departures from the normal optimum stopped at two million nodes with only one survivor found. Its completeness check failed. We kept that outcome and [tightened the search](schedule_fault_check.py) without increasing the cap. On pair 7 the normal change is largest. The adversary can force its worse value regardless of the choice there. Reserving this cost limits the departures possible elsewhere. We enumerated those remaining possibilities, tried both choices on pair 7 and checked every single swap for candidates that won initially. The search finished after 10,559 nodes. It agreed on the count, first policy and worst gaps.

## A count that remains unresolved

Without any faults, counting *all* joint winners proved harder. The first search stopped after two million nodes with 935,382 winners confirmed and 5,413,066,861,760 patterns unresolved. The separate deviation search also stopped, with 810,923 confirmed. Two further capped searches accepted whole subtrees if both upper bounds won and pruned those failing either lower bound. Intersecting the resulting intervals gives **21,524,584 to 5,258,469,210,823** winners. Partial counts overlap and cannot be added. This uncertainty concerns the number of initial winners only.
