# Why a balanced sweep can still hit both extremes

Choose the worst order for every storm pair independently. Then impose the same totals and nearly equal counts in every fold. For packed squared drift, **every one of the 48 permitted count tables still allowed the unconstrained worst case and the unconstrained best case**, separately against each control. The two extremes use different assignments.

| Control for packed squared drift | Pairs with equal costs across orders | Tables allowing both extremes |
|---|---:|---:|
| main | 105 of 164 | 48 of 48 |
| scaled | 104 of 164 | 48 of 48 |
| coarse | 86 of 164 | 48 of 48 |

The costs are differences between the two methods' squared drift losses after [integer rounding](BalancedSweepPlan.md). Equal costs can free up places in the count table. They do not mean a zero score or identical images. Ties alone do not explain the result. In every comparison some fold had enough nonflat rows that sending them all to the least frequent order would overflow its quota.

## Checking whether a quota blocks an extreme

For each storm, list all orders that attain its minimum. For each subset of orders count the storms whose entire list falls inside that subset. The count cannot exceed the available places in the subset. These inequalities are also sufficient by the bipartite matching criterion, treating each quota place as a separate vertex. Indeed any set of storms can reach all the places in the union of their lists, and the inequality for that union covers at least those storms.

We checked all 15 nonempty subsets in each fold and repeated this for maxima. The checks agreed with the [cost optimization](SweepFolds.md). The packed absolute error against coarse reached neither unconstrained end in any table. Raw absolute error against scaled reached each end in 36 tables, but only 24 tables admitted both. Those gaps stayed positive.

See the [plan](SweepSlackPlan.md), [report](sweep-slack.txt) and [independent feasibility check](sweep_slack.py). Counts describe the same inspected synthetic pairs. They do not measure the probability of an extreme.

[Did rounding create an optimum?](SweepExact.md) · [How stable are the signs?](SweepReplay.md)
