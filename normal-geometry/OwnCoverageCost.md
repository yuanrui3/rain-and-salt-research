# What does independent coverage cost?

For 164 synthetic training pairs and two model arms, replay with independently predicted coverage passed the [four numerical gates](ReplayCost.md) at **7,616 bytes**. Reference coverage took 6,632 bytes. Both counts include the network's 915 scalar parameters and 128 fixed site features stored as binary32. Both decoders use binary64 arithmetic. [Exact coverage reuse](CoverageReuse.md) reduced the predicted stream to 6,866 bytes.

Each pair stores eight 13-bit frost values. Using one predicted coverage byte per arm, order and schedule takes eight bytes per pair instead of two shared reference bytes. The difference is 984 bytes at every depth. We retained duplicate values and counted each record. Code, inputs needed to train or resume either model, and scene assets are excluded. These payloads allow fixed-site material replay only.

| Coverage | Parameter bytes per value | Passing frost bits | Minimum total bytes |
|---|---:|---|---:|
| Reference | 4 | 13–16 | 6,632 |
| Predicted | 4 | 13–16 | 7,616 |
| Reference | 8 | 13–16 | 10,804 |
| Predicted | 8 | 13–16 | 11,788 |

## Two sources of discrepancy

Changing coverage alone changes the continuous target. Before serialization the peak angular difference reached 0.02527° and the peak roughness difference reached 0.001699. Relative to reference-supplied drift, the discrepancy was 14.67–16.18% for normals and 13.72–15.14% for roughness. These are differences between model inputs propagated to outputs. Neither target establishes real ice behavior.

For compression we compared each stream with its own continuous target over all 164 pairs, including inactive sites. The following RMS scores use millionths, with Euclidean length for a normal and absolute value for roughness. Drift compares the wet-first minus dry-first contrast across the two schedules. Error is the RMS of the drift difference.

| Predicted coverage, binary32, 13 bits | Original drift | Error | Replayed drift | Relative error |
|---|---:|---:|---:|---:|
| main normal | 54.580 | 2.947 | 54.349 | 5.40% |
| both normal | 55.659 | 3.302 | 55.303 | 5.93% |
| main roughness | 328.188 | 19.207 | 326.583 | 5.85% |
| both roughness | 334.264 | 21.506 | 332.780 | 6.43% |

Twelve bits passed the endpoint gates here but gave 11.38–12.94% relative drift error. Nine and eleven bits reversed the roughness RMS ordering for both coverage sources and both parameter precisions. No normal ordering reversed. At 13 bits with predicted coverage and binary32 arrays the signed normal gap (both minus main) fell from 1.079 to 0.955 millionths, while the roughness gap increased from 6.076 to 6.197. Preserving an ordering alone leaves its magnitude uncertain.

See the [retrospective plan](OwnCoverageCostPlan.md), [scorer](own_cost.py), [scalar checks](test_own_cost.py) and [all scores](own-cost-verified.txt). The first comparison in the report changes only coverage. Each subsequent row compares serialization to its own target. The two prediction paths agreed on coverage bytes exactly and continuous fields within 1e−12. The four gates measure numerical agreement on previously inspected data. They do not establish visual equivalence or transfer to new storms.
