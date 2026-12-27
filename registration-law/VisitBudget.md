# Small symmetric moves limit changes in joint success

The [fraction changed](VisitShift.md) alone allows long jumps. Under the [planned checks](VisitBudgetPlan.md), even moving every offset by up to 0.3125 mm per coordinate cannot shift the synthetic neural joint probability by five percentage points if visits are exchangeable and both marginals uniform.

For offsets X,Y and binary visit indicators A,B, exchangeability gives the change from a shared offset as −E[(A(X)−A(Y))(B(X)−B(Y))]/2. This equals the directed mass from first-only to second-only minus that from both to neither. Bounding each separately allows cancellation. A whole-cell swap preserves uniform marginals and realizes the stated directional lower bound. Each possible directed pair lies on an edge of the expanded grid graph up to null boundaries. Each vertex can carry at most 1/16384 of total mass, so a verified cover bounds even fractional assignments.

Columns give maximum coordinate movement in cells, direction, achievable and upper counts in units of 1/16384, then decisions for five and ten percentage points.

```
4 increase 5 38 excluded excluded
4 decrease 10 62 excluded excluded
8 increase 49 121 excluded excluded
8 decrease 67 178 excluded excluded
```

At eight cells the upper bounds are 0.739 points upward and 1.087 downward, rounded up. The intervals leave smaller changes unresolved. They do not describe asymmetric motion or measured camera drift. The [directional check](VisitDirected.md) drops exchangeability.

Run `python -B registration-law/test_visit_budget.py` for the independent interpolation, swap, cover and exhaustive small graph checks.
