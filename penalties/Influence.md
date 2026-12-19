# Is the drift tradeoff widespread?

The [original comparison](Plan.md) and [rounding analysis](Packing.md) report pooled drift. Lower thickness drift and higher material drift in the pooled scores need not occur in the same weather pairs. This retrospective check fixes the summaries before computing the breakdown. It cannot change the original decision.

## Reuse and unit

Replay the [audited predictions](Inputs.md) once using the released code. Compare only the original primary contrast, **both minus main**. Retain all 164 inspected training pairs in original order, both schedules, fixed reference coverage including closed gates, and 16 registered material sites. Keep each out-of-fold prediction fixed throughout. Omission below means omitting a pair or fold from scoring only. Do not change a fit, access new groups, or interpret the overlapping training sets as independent replications.

## Summaries

For each pair compute the late minus early change in the wet-first minus dry-first response. Let E be its squared norm averaged over sites, using one value for thickness and summing the three squared components for normals before averaging. Report thickness once and roughness and normals with both byte and continuous frost. Use RMS = sqrt(mean E) across the included pairs. Differences are higher minus lower interaction weight. For every difference of RMS values use the original absolute 1e−9 tie tolerance.

1. Report both RMS values and their difference pooled, inside each of four folds, and after each whole-fold omission. Count lower, tied and higher differences after each possible single-pair omission. Retain extrema. Label any pooled direction lost to a tie or reversal under either kind of omission.
2. Count pairs with lower, tied and higher single-pair RMS. Separately for each precision, tabulate all 27 combinations of the three direction labels in thickness, roughness and normals, including empty cells. Count the exact pooled pattern (lower, higher, higher). Give the all-pair denominator even when some sites have no support.
3. Let d be the pair's E for both minus E for main. Report the sums of positive and negative contributions separately and the fractions of total absolute contribution carried by the largest one and five absolute contributions. These shares describe concentration before cancellation. If all contributions vanish report them as undefined. Do not use the net change as denominator.

## Checks and limits

Recover the recorded folds by an independent traversal of the strata. Reconcile all ten pooled RMS values with the published reports to 1.01e−9 absolute. Independently group the four cell values by history and verify pair energies. Check fold sums, signed decomposition, the omission formula against direct exclusion for every pair, joint counts against marginal counts, and the lower/tie/higher convention. Report any failure before revising. The comparisons describe sensitivity of existing scores only. They cannot establish intervention effects, perceptual relevance or performance on another storm population.
