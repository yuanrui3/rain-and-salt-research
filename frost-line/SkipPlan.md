# Can a missing observation erase the warming flag's advantage?

In the [temperature comparison](TrendResults.md) splitting by recent warming lowered the steepest required reflectance response in every record at the common allowance. We ask whether that strict drop can disappear **even while the two visits forcing the original temperature-only limit remain present**. A dropped difficult visit alone cannot count as a reversal. This is a retrospective stress test on the same six records.

## Unchanged measurements

Use the same files, exact mean temperatures, three reflectance bands, two interval rules and per-file maximum slope calculation as in the [flag protocol](TrendPlan.md). Keep the initial observation as context only. Keep the last visit. A skip removes one or more entire intermediate observations from the log. For every retained visit after the first, recompute the flag from the preceding **retained** temperature. A strict increase is one, otherwise zero. Nothing about the underlying physical trajectory changes. Visit counts need not represent equal elapsed times.

First reproduce the archived temperature-only and flagged limits. Denote the full temperature-only limit by B. A schedule qualifies if the recomputed flagged limit equals B, including equality at infinity. Removing visits cannot raise the temperature-only limit. Splitting the retained readings into classes cannot raise it either. Therefore every qualifying schedule also has temperature-only limit B on its retained rows. A tie between the predictors at a smaller limit does not qualify.

## Primary decision and controls

At the common 0.02 allowance, test **all** single intermediate omissions separately for each file. Report how many preserve B in the temperature-only comparison, and how many also reach B with the recomputed flag. Report whether any qualify. Include a control that removes the very same observations while retaining the flags computed at full cadence. If the full flagged limit is below B, the retained original flags cannot qualify. Report exact counts only. These are possible omissions, not estimated event probabilities.

Repeat at the earlier file-specific floors. If the full record has no strict drop, mark it as already tied, give the counts separately and do not call any omission a lost advantage. This includes the previously known infinite tie. Keep all files, even when no omission qualifies.

## Minimum number of deletions

As a secondary diagnostic find the smallest total number of intermediate omissions that qualifies, allowing separated gaps. Report zero for an initial tie and unreachable if none exists. Retain an exact witness and verify that deleting fewer cannot suffice. Record the number of separate omitted runs and longest run for one minimum witness. Break ties by lexicographic order of the increasing tuple of omitted zero-based indices. No extrapolation to seconds.

For a positive B, some visit pair i < j must attain B in one band. To preserve both visits while making their recomputed flags equal, the predecessor of i must be some p before i. The predecessor of j must be q with i ≤ q < j. Choose those predecessors and delete only the two open index intervals (p,i) and (q,j). This suffices if the flags agree. Conversely a successful schedule must delete at least these intervals for one such pair. Minimize their combined size over all maximizing pairs and valid predecessors. This handles infinite B by using all disjoint equal-temperature pairs. Zero B is already a tie.

## Verification

Independently recompute every one-deletion decision by rescoring the retained rows and by checking membership of the limiting pairs. For the general minimum, compare predecessor enumeration to a shortest path through retained indices that forces both limiting observations to have the same specified flag. Recheck each selected witness with the direct slope calculation. Before measurement, test invented finite and infinite cases, endpoint constraints, no recovery, ties, repeated maxima and separated skips against exhaustive subsequence enumeration. Publish this design before scoring the new schedules. No raw measurements or held-out groups enter the publication.
