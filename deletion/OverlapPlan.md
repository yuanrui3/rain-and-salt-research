# Does a storm need to show the pattern itself to change the pooled result?

This retrospective diagnostic links two published analyses by original storm index. Their marginal results are known. The [individual comparison](../penalties/Concentration.md) found the pooled directions in 12 of 164 pairs with eight-bit frost and 26 with continuous frost. The [deletion comparison](Results.md) lost at least one pooled direction after removing a pair from both training and scoring in 38 and 2 cases respectively. Neither set of counts says how often the same index was involved. Publish this definition before computing that intersection.

## Two questions about each index

Retain the original two objectives, four folds, 164 inspected training pairs, two frost encodings and five drift channels. Use the same higher-weight minus lower-weight RMS change throughout. Keep the original dead band, with equality at ±10⁻⁹ counted as a tie. The pattern requires a strict decrease in thickness drift together with strict increases in roughness and normal drift. Ties fail that conjunction.

* **Individual.** Did this pair display the pattern when scored by its original out-of-fold predictions?
* **Omission.** Did the other 163 pairs lose the pooled pattern when this index was removed? Keep scoring alone and removal from training as well as scoring separate.

For each precision and each omission rule, report a two-by-two table of these indicators over all 164 indices. Also report their feasible intersection range given only the margins. Give the sorted indices of the intersection. Keep the eight-bit comparison with refitting first. Do not select a precision or omission rule by the resulting overlap.

The set of individual examples can cover all failures only if every failure lies in their intersection. With eight-bit frost at least 26 of the 38 full-deletion failures must lie outside the 12 examples by counting alone. The remaining question is how far this bound can be sharpened. A nonempty intersection would establish that both roles can occur together on these data. A zero count would rule out that coincidence here only.

## Checks

1. Use the [released cross-fitted predictions and pair energies](../penalties/influence.py) for the individual labels. For each channel and objective, independently sum the retained squared magnitudes and confirm the 163-pair RMS against the fixed-fit entries of [the deletion archive](scores.txt) to absolute tolerance 10⁻⁹. Check all fold assignments and reject duplicate, missing or misordered identifiers before combining records.
2. Recompute both deletion patterns directly from the archived RMS columns. Verify every sign against its stored label. Confirm all individual sign triples against [the published table](../penalties/influence.txt) and both omission margins against [the deletion summary](summary.txt). Stop on any discrepancy.
3. Recount each cell by direct sets and by a second traversal of the paired indicators. Check the feasible ranges by enumeration on small invented sets, including ties, identical sets and disjoint sets. No new fit, alternate threshold, new grouping or held-out observation.

Sharing an index does not isolate why a fit changed. The index contributes to three other training folds, while its own original predictions come from a model trained without it. Deletions overlap and do not support an independence test, prevalence estimate or claim about another storm population.
