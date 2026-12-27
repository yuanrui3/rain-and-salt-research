# A displacement limit still helps when drift has a direction

At 0.3125 mm maximum movement per coordinate, the synthetic neural joint win rate can gain at most 1.398 percentage points or lose at most 1.813 points, rounding upward. This excludes five and ten points in either direction even after dropping the [symmetry assumption](VisitBudget.md). Both visit offsets must still be uniform on the same square. These bounds do not predict the distribution of camera errors.

## Why check direction?

Consider three equally likely cells labeled by the two visit wins (1,0), (0,1), (0,0). Moving each to the next cyclically gives a joint win on the first cell. Reversing the cycle gives none. Both preserve the marginals. The symmetric product formula would average the two directions.

Write a,b for the two event indicators evaluated at offset X and c,d for the same events at offset Y. The change in joint probability from the shared offset equals the expectation of each expression below because X and Y have the same distribution.

    a(d−b)     (1−a)(b−d)     d(a−c)     (1−d)(c−a)

For instance E[ad−ab] equals E[ad−cd] because E[ab] equals E[cd]. The complements use E[b−d] and E[c−a] equal to zero. Keeping only positive contributions bounds gains. Keeping only magnitudes of negative contributions bounds losses. Each contribution requires a specific source event and destination event. The corresponding bipartite graph allows any compatible labels and one extra cell of center distance per axis. Covering every eligible edge bounds the directed mass since each endpoint has mass 1/16384. Take the smallest of the four bounds. Each earlier symmetric swap remains feasible.

## Results

Columns are cell limit, direction, achieved count, four upper certificates in expression order, their minimum and decisions for five and ten percentage points. Divide counts by 16384. The four-cell limit is 0.15625 mm.

```
4 increase 5 124 819 1129 1030 124 excluded excluded
4 decrease 10 145 799 1159 1023 145 excluded excluded
8 increase 49 229 1306 1744 1638 229 excluded excluded
8 decrease 67 297 1263 1805 1622 297 excluded excluded
```

The gap between achieved and upper counts remains unresolved. Looser certificates alone do not establish that directed drift increases the attainable change. The [plan](VisitDirectedPlan.md) specifies the checks. Run `python -B registration-law/test_visit_directed.py` to verify all four identities on four-cell permutations, independently reconstruct event sets, and check each matching against an equally sized cover with row bit masks.
