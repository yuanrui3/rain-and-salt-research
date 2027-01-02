# O1an · Retaining joint alarms through a blinded replay

January 2, 2027. Secondary implementation check after [the joint probability example](../vision-memory/JointRecovery.md). This uses the known [review fixtures](ReviewScore.md). No new field data, model fitting or changes to [O1](Protocol.md). The previous 720 eligible and 7,056 unresolved schedules are known regression targets, not new predictions.

## Question and contract

Can we preserve the temporal pattern and pairing of the two methods' alarms without guessing the number of samples in a two-second window? A correct count of one alarm out of two cannot distinguish 01 from 10. For two events, the pairings (00,00), (11,11) and (00,11), (11,00) have the same per-method histograms but different paired agreement.

Use the original two-reviewer comparison on a complete sealed roster. Keep exclusions, missing references, clocks, support and predictions unchanged. Freeze both prediction tables once before scoring, as an iterator may be consumed or regenerated with different values. Derive words only from the exact same entries that went into the comparison, joined by full key and ordered by the returned recovery indices. Preserve both words together, their length and positions within the private evaluation. Require the bit sums to reconstruct the original counts exactly with the existing inclusive half threshold. Do not expose identities or labels to predictors.

Preserve every unresolved event and all reasons without emitting a partial word. Keep complete events of other lengths separate. In particular, never shorten a three-observation event to its first or last two, fill a missing sample with zero, or merge 01 with 10. Tabulate the paired words only within each length. Keep all scheduled event slots, even those with identical observations. Do not treat slots as independent drives. The diagnostic does not replace the original scores.

## Fixed synthetic checks

1. On the known five-slot example at 6.025 s, vary both binary prediction vectors independently over all 32 × 32 combinations. Use the standard two-sample and shifted three-sample examples. Independently take the actual bits at positions (2,3) and (1,2,3), respectively. Every cell of the respective 4 × 4 or 8 × 8 paired table should have the same count. Check that positions outside these windows have no influence on either word. Keep the full Brier and missed-obstruction comparisons.
2. Use the original 6⁵ review schedules with fixed A and B. Independently require full support in slots 2 and 3 plus a clock at slot 1. Only the 720 supported cases should give (10,01). Count all other cases in the unresolved denominator, preserving overlapping reasons. Add an earlier observation end and a straddling exposure as censoring controls.
3. Swap the predictors, permute table and review order separately, use a single-use iterator, include exact half and nearby fractions, and reject missing, duplicate or substituted keys. A source that supplies a different order or different scores on a second iteration must not change the result. Check the illustrative two-event pairing contrast above. Use the original score and support as regressions and separate hand-index expectations for the words. Record any discrepancy before changing the design.

No pooled claim about elapsed alarm duration, lane accuracy, real obstruction rates or driving performance is supported.
