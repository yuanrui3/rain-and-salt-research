# Where does the storage requirement change?

At fixed unit gain, seven carefully selected readings identify weather order in this synthetic example. At 500 parts per million of gain uncertainty the minimum is ten. Near 710 parts per million the complete panel itself can be ambiguous.

![The minimum rises from seven through twelve. At the final threshold the entire 64-byte record can match.](rank-frontier.svg)

The horizontal axis is the radius of a closed gain interval centered on one. At each radius a single set of positions must work throughout that interval. We can redesign the positions when the radius changes. Each comparison uses the same gain in both histories and the [five sampled times](RankBudget.md). A larger band cannot restore a failed design, even if individual gains farther away happen to work.

| Gain radius in ppm, rounded | Change | When the change applies |
|---:|---|---|
| 83.926057 | 7 to 8 bytes | Immediately above the exact radius |
| 171.440188 | 8 to 9 bytes | At equality |
| 491.801859 | 9 to 10 bytes | At equality |
| 648.161824 | 10 to 11 bytes | At equality |
| 688.839677 | 11 to 12 bytes | At equality |
| 709.790053 | 12 bytes to impossible | At equality |

The [exact thresholds](rank-frontier.txt) govern equality. There are six finite sizes. Each row of the report lists a design that survives to the end of its size range. The first transition is open because it comes from dimming through a half-up rounding boundary. The others occur on the brighter side.

## Checking both sides of every step

The [search](rank_frontier.py) starts at unit gain and maintains separate panels for increasing and decreasing gain. It records when each new constraint first becomes necessary. At equal radius, increasing-gain changes apply at the threshold. Decreasing-gain changes apply just after it. A search for a new record is needed only when the current one fails.

A [separate check](rank_frontier_check.py) uses the reported candidate pairs to reconstruct a sufficient subset of constraints by direct integer arithmetic. It rejects all smaller sizes from these constraints alone. It also inverts the rounding cells for the preceding design across the entire smaller band. These upper and lower checks, together with monotonicity in radius, exclude missed size changes between the reported steps.

The [plan](RankFrontierPlan.md), [verification counts](rank-frontier-check.txt) and [figure calculation](rank_frontier_figure.py) concern fixed raw readings on the inspected synthetic materials. This is a sensitivity result. It does not set a tolerance for actual cameras, extend to time between the five readings or predict visible image quality.

[Holding the gain at the failure threshold](RankCause.md) isolates the roles of timing, material, update schedule and precision.
