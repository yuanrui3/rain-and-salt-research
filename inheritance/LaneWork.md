# Duration sorting hid the saving from frozen intervals

With 32 slots per group, the [frozen product](FrozenProduct.md) saved no padded updates in the original order. Sorting by duration reduced the count for both solvers to 9,216, again a tie. Sorting instead by the number of updates needed at the start of each interval reduced the product count to 7,104. The uniform solver stayed at 9,216.

The [plan](LaneWorkPlan.md) keeps the same replay and changes only the accounting. Within each order, schedule and interval we split 164 lanes into fixed groups. A group pays its full width for each iteration until its last active lane finishes. This includes unused slots in the final group. The 32-slot case therefore allocates 192 slots per batch. Its original-order cost can exceed the earlier count of 11,808 for one 164-slot batch.

| Width | Order | Uniform | Product | Saving | Margin |
|---:|---|---:|---:|---:|---:|
| 32 | input | 13824 | 13824 | 0 | 0.0000 |
| 32 | duration | 9216 | 9216 | 0 | 0.0000 |
| 32 | updates | 9216 | 7104 | 2112 | 0.6439 |
| 8 | input | 11648 | 10944 | 704 | 0.2146 |
| 8 | duration | 8000 | 8000 | 0 | 0.0000 |
| 8 | updates | 8000 | 5976 | 2024 | 0.6171 |
| 16 | input | 12608 | 12192 | 416 | 0.1268 |
| 16 | duration | 8320 | 8320 | 0 | 0.0000 |
| 16 | updates | 8320 | 6336 | 1984 | 0.6049 |
| 64 | input | 13824 | 13824 | 0 | 0.0000 |
| 64 | duration | 10496 | 10496 | 0 | 0.0000 |
| 64 | updates | 10496 | 8064 | 2432 | 0.7415 |

Input preserves the original order. Duration and updates sort from largest to smallest, retaining input order on ties. Margin is the saving divided by 3,280 lane intervals. At width 32, an additional cost equivalent to 2,112 padded updates across the replay would consume the entire advantage of grouping by updates. This includes any difference in the cost of computing the product, sorting, moving data and restoring lane order. We measured none of those costs.

## Why this is a lower bound

At iteration j, let m lanes need at least j updates. Any arrangement needs at least ceil(m / width) groups active at that iteration. Sorting by decreasing updates puts all m lanes first and attains this bound simultaneously at every iteration. Duration sorting achieves the same minimum for the uniform solver because its count increases monotonically with duration. The product can collapse a long frozen interval to one update, so duration alone lost that property at all four widths here. The updates rows therefore also compare the product to the duration-sorted uniform solver.

The [calculation](lane_work.py) checks the original active and padded totals and restores lane costs after each permutation. A [second traversal](test_lane_work.py) rebuilds counts from the same starting states and forcing rates, enumerates occupied groups at every step and checks small constructed cases by exhaustive permutation. These are synthetic training histories and ideal grouping counts. The analysis establishes no hardware speedup. Extending the [shortcut to liquid intervals](LiquidProduct.md) further reduced active updates but exposed a rounding failure near freezing.
