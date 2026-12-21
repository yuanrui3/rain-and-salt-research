# How many histories actually have to change codes?

A [five-bit example](StableResults.md) separated both orders on every synthetic windshield night. Its codes changed for 26 of the 1,024 individual histories under a change in solver resolution. Requiring no changes made two nights impossible to separate. Can fewer histories change while still distinguishing the two orders on every night? The previous threshold construction minimized the number of cuts. It gave no minimum for how many histories must change.

This is a retrospective follow-up on the same inspected nights. Freeze the comparison before solving it. Keep the original failure under exact stability. An improved trade-off here would not retroactively make that test pass.

## Decision

Reuse the same two binary64 arrival readings per history and the [training prefix and input checks](StablePlan.md). One shared monotone threshold table must distinguish the two weather orders on each of the 512 nights **separately at both replay resolutions**. A history counts once if its two readings receive different codes, even if the two codes differ by several levels.

The primary statistic is the minimum number of changing histories with at most 31 cuts, corresponding to five bits and a separate shared table. Claim improvement over the earlier construction only if the optimum is strictly below 26 and there are zero collisions at both steps. Report the minimum also with 27, 28, 29 and 30 cuts and with no budget on cuts. Include infeasible budgets. Confirm that 28 cuts are necessary and sufficient for separation without a stability objective. For each feasible budget return an optimal witness with the fewest cuts. Break remaining ties by the smallest last cut, then the smallest penultimate cut and so on. Identify cuts by zero-based ranks among sorted distinct readings. The threshold is the reading at that rank and equality goes to the higher code.

For each witness report nights with changes, total absolute code difference over all histories and maximum single-history jump, without optimizing those quantities separately. A solution that changes only a few histories could still [move a changed code by several levels](ChangesExample.md). A table using different thresholds per resolution is excluded. Neither this objective nor its witnesses describe prediction accuracy on later nights. The weather-order bit remains a simple control if actual order can be saved.

## Two ways to certify the optimum

Partition the sorted distinct readings into nonempty consecutive cells. This covers every assignment by shared thresholds up to unused labels, since the code can only increase with the reading. Empty cells can be removed without changing the collision or stability decisions. A cell is legal exactly when it contains no two readings of opposite orders from the same night and resolution.

1. On each legal cell count histories with **both** readings inside. Maximize the sum of those counts over a partition. A history contributes to at most one cell. Subtract the maximum from 1,024. For a prefix ending before index j, compare the legal last cells [i,j) after optimal prefixes ending at i. Use the exact number of cells as the second index for budgeted solutions. Also compute the best unrestricted solution on the same acyclic graph, retaining the fewest cells at equal score.
2. Independently charge each changed history to the **first** threshold that separates its two readings. If the preceding cut was i and the next cut is j, charge histories with lower rank in [i,j) and upper rank at least j. Use zero as a left sentinel and the number of distinct readings as a final sentinel, with no charge there. A legal next cut can be no later than the earliest deadline of any unseparated pair whose low reading is at or after i. Solve backwards from the final sentinel. Check minimum changes and minimum cut count against the first method for every budget.

Before solving on the training prefix, check both recurrences against exhaustive threshold subsets on small constructed logs. Include duplicate values, equal readings within a history, ties across the two orders, and a case where a single history crosses several cuts. Directly re-encode the original readings with each recovered threshold list. Check every separation and the number of changing histories. Reconstruct the earlier 28-cut control including its 26 changed histories. A discrepancy blocks interpretation. Keep all outcomes, including equality with the earlier control or infeasibility.

Run `python -B memory/test_changes.py` on constructed fixtures. After publishing the plan, run `python -B memory/changes_score.py` to obtain the table and cut ranks.
