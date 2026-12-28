# When the template bank lacks the actual material

With the schedule supplied, seven readings identify weather order in the [full synthetic bank](RankSchedule.md). What if the decoder has only neural templates while the observation uses the reference material?

We require at least one explanation at a constant gain in the tested band. If exactly one weather order fits, return it. Otherwise abstain. Both materials are included in the original separation check, so dropping one can remove a correct explanation but cannot introduce an opposing one.

| Observed material | Templates from | Surface and time | Always covered out of 480 | Covered at nominal readings |
|---|---|---|---:|---:|
| Reference | Neural | Supplied | 440 | 480 |
| Reference | Neural | Unknown | 461 | 480 |
| Neural | Reference | Supplied | 426 | 480 |
| Neural | Reference | Unknown | 459 | 480 |

Every nominal observation gives a decision. Under the allowed errors and gain variation, **19 reference and 21 neural candidates** can force abstention when surface and time are unknown. All 480 in each direction are covered when the decoder includes the source material. These are possible abstentions, without a distribution over readings.

Why does supplying more context appear to hurt? Here we require a template consistent with every supplied field. Once the correct material is missing, a different surface or time can sometimes give the right order for a different reason. That explanation disappears if the observer insists on matching the original surface and time. An observer free to ignore those fields can always use the less restrictive rule.

## Exact coverage

Split the gain range at all rounding transitions. On each interval the attainable readings form an integer box. For each generating box we check whether the union of correct-order boxes covers it. One method splits at the interval boundaries of the templates, one coordinate at a time. A second subtracts each template box in turn. We inverted the gain inequalities for each uncovered witness and checked for intersections with opposing templates.

The [report](rank-transfer.txt) uses 0 for reference, 1 for neural, same for known surface and time and all for unrestricted surface and time. Each first failure gives weather order, timed row and seven bytes. The [plan](RankTransferPlan.md) and [code](rank_transfer.py) use the existing training examples. The positions were selected with both materials available, so this is a decoder sensitivity check on known candidates.

[What if only normals or roughness change?](RankComponent.md)
