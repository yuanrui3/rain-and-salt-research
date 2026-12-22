# Does the order advantage survive a change of material?

The [earlier forecast](../forecast/results.txt) reports neural roughness errors averaged over sites and both histories. At two seconds these were 0.136024 for uniform and 0.052984 for ordered. They do not identify the larger joint error within each pair. The [order study](OrderResults.md) used the analytic material on both sides. This retrospective check holds the fitted endpoints fixed and changes only the material on predicted states. Freeze before scoring.

## Decision

Reuse all [order inputs and folds](OrderPlan.md). The primary group is the 121 uniform collisions at two seconds. Report the other 391 and all 512 separately, then repeat at ten seconds. Compare the uniform byte with seven frost bits and one correct order bit. Keep analytic targets. The metric remains the larger over histories of Euclidean response error in frost and 64 registered roughness values divided by eight on roughness coordinates only.

For each method and night let A be the analytic loss and N the frozen neural loss. Let B be the larger across histories of the RMS over sites of the difference between neural and analytic roughness action changes on the same forecast endpoints. By the reverse triangle inequality and the maximum operation, |N−A| ≤ B. Hence the neural advantage (uniform minus ordered mean loss) is at least the analytic advantage minus the sum of both mean B values.

Primary test: is this lower bound greater than 1e-10? Otherwise report failure to establish robustness by this bound, even if the observed advantage is positive. Report both advantages, both budgets and the lower bound. Count individual nights with a strictly positive lower bound and those with an observed gain greater than 1e-10, applying the same tolerance to both. A group guarantee does not require every night to improve.

## Checks

Match all six analytic means per replay in [the archive](order.txt) within 1e-9 and all pooled neural roughness errors in the forecast archive within 1e-10. Check the inequality per night and verify that every individually guaranteed gain occurs. Reconstruct the pooled means from both groups. Check a constructed switch of the maximizing history, identical materials and a ranking reversal. Suspend conclusions on any mismatch. No retraining, new histories, neural oracle comparison, normal metric or visibility claim.
