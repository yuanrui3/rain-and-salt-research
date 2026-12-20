# Does the pooled result survive removing a storm from training as well as scoring?

The [original omission check](../penalties/Concentration.md) removed each storm pair from scoring with the fitted models fixed. All three pooled directions survived every omission with eight-bit frost. With continuous frost, omitting pair 30 reversed both material comparisons. But a weather pair withheld for its own prediction also helped fit the predictor for three other folds. This retrospective audit separates those roles.

Publish this plan before running deletions. Use only the 164 inspected synthetic training pairs from the [interaction comparison](../penalties/Plan.md). Keep the reported fits and the failed joint decision intact. No new groups, fitting choices, response targets, thresholds or tuning. The 164 deletions overlap heavily. Their counts measure sensitivity within this dataset and cannot estimate population probabilities.

## A baseline and two deletions

Keep the original four fold labels and order. For each zero-based selected index j from 0 through 163, remove the entire pair including both weather orders and both schedules. Score each of the remaining 163 exactly once, at the original 16 sites including closed gates. For the original lower and higher interaction weights, called `main` and `both` in the code, compare these three conditions.

1. **All pairs.** Use the original cross-fitted predictions and all 164 scores as a common baseline.
2. **Scoring only.** Omit j from the scores and leave all predictions fixed.
3. **Full deletion.** Also remove j from every training set containing it. Recompute training means, population deviations, nonlinear features and coefficients using the original recipe. Within the fold of j, predictions for every retained case must stay unchanged because that fit had already excluded j. Do not redistribute cases to fill the gap or select an objective after deletion.

For each channel compute the difference D in root mean square drift for the higher interaction weight minus the lower. First form the late minus early change of the signed wet-first minus dry-first response. Square and sum components, then average over sites and then over retained pairs before taking the square root. Use thickness, roughness and shading normals, with the material evaluated at both eight-bit and continuous predicted frost, unchanged coverage and the frozen network. Keep the [original conversion](../penalties/Packing.md). Treat |D| ≤ 10⁻⁹ as a tie.

Report D for all three conditions. The change due to dropping a score is D(scoring only) − D(all). The additional change after removing its training contribution is D(full deletion) − D(scoring only). The latter comparison uses identical scored cases. The order of this decomposition is fixed. Neither term identifies a physical cause.

## Decision and reporting

**Primary.** Do lower thickness drift and higher eight-bit roughness and normal drift survive every full deletion together? A tie or reversal on any of the three defeats that statement. Report the joint count and every failing index. A positive answer is no evidence of improved accuracy.

**Secondary.** Apply the same rule with continuous frost. For all five channels provide the original RMS values, both RMS values and D for each deletion condition, the full three-by-three table of directional changes between scoring only and full deletion, and the minimum and maximum additional change with their indices. Report both omission results explicitly for pair 30 because it was identified in the earlier analysis. Keep every result, including near ties. No significance tests or confidence claims.

## Independent checks

- Reproduce the [earlier pooled and fixed-fit scores](../penalties/influence.txt) and the two [continuous reversals](../penalties/exclusions.txt) before interpreting new comparisons. Match printed RMS values within 1.01 × 10⁻⁹ and all direction counts exactly. Reconstruct the four fold labels independently from the ten strata. Require original sizes 45, 42, 39 and 38.
- Check each training index set and one prediction per retained pair. Require exclusion of both j and the entire validation fold from all preprocessing and coefficient fits. Verify that recomputing features using only the fitting rows agrees with those rows from the full design within 10⁻¹². Reuse the unchanged fold and independently rebuild it for the first pair of each fold.
- For each changed fold and objective, compare the projected ridge solve with augmented least squares on direct cell differences. Require agreement within 10⁻⁹ absolute on training and validation corrections before clipping. Check all predicted byte codes after clipping against the second solution. Retain any disagreement and stop interpretation if checks fail.
- Independently rebuild full deletion for indices 0, 30 and 163 by dropping the raw rows before calling the [original cross-fit routine](../penalties/study.py) with the surviving fold labels. Require identical byte codes, state predictions within 10⁻⁹ absolute, matching drift directions and both RMS values within 1.01 × 10⁻⁹. Verify table counts and all changes by a second reduction of the archived scores. Test for missing cases, altered fold labels, swapped objectives and direction changes.
