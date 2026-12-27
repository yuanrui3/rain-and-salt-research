# When a steadier and more accurate ice prediction gives less stable shading

**Nine of 164 previously studied storm pairs showed all four changes with eight-bit frost.** The thickness contrast was steadier and closer on average to the reference, yet roughness and shading normals both varied more with update timing. The same pattern occurred on twelve pairs with continuous frost. Only four pairs showed it at both precisions.

These are comparisons of the higher interaction weight with the lower weight in the [original synthetic experiment](Plan.md). The [retrospective plan](JointAccuracyPlan.md) fixed the joint count after the separate thickness and material counts were known. There was no new test population.

## A closer look at the 67 steadier pairs

Predict the thickness difference between wet-first and dry-first weather twice, once with an early update and once with a late one. Thickness drift is the absolute difference between those predictions. Accuracy uses the mean of their absolute errors against one reference. A smaller mean error need not mean a smaller error at each schedule.

The [thickness comparison](StormInterval.md) identified 36 steadier pairs with lower error and 31 with higher error. The [material comparison](Concentration.md) identified 12 steadier pairs with both shading drifts higher under eight-bit frost and 26 under continuous frost. How do these groups overlap?

| Frost input | Thickness error | Both shading drifts higher | Range from separate counts alone |
|---|---|---:|---:|
| Eight-bit | Lower | 9 of 36 | 0–12 |
| Eight-bit | Higher | 3 of 31 | 0–12 |
| Continuous | Lower | 12 of 36 | 0–26 |
| Continuous | Higher | 14 of 31 | 0–26 |

For two sets of sizes x and y among 67 pairs, the overlap ranges from max(0, x + y − 67) to min(x, y). Neither marginal summary forces even one example with better thickness accuracy and higher drift in both shading channels. The observed overlap requires following the same storms.

The table uses the ten-second reference. Substituting the two-second replay from the same starting states changed **zero of 164 classifications** at each precision, including zero of the nine primary cases. Of the pairs with all four changes, five occurred only with eight-bit frost and eight only with continuous frost. The two precisions share physical predictions. Counts across them cannot be added as independent evidence.

## What the labels mean

The [full table](joint_accuracy.txt) has one row per combination, including zeros. Columns D and A describe thickness drift and mean absolute contrast error. The next two labels describe drift of the roughness contrast and the normal contrast. L, T and H indicate lower, tied and higher values. Each comparison uses an absolute tie band of 10⁻⁹ in its own units. Material drift uses root mean square over all 16 sites, including closed gates, with the squared vector components added before averaging. The coverage comes from the reference.

The [calculation](joint_accuracy.py) reads both models and both references from one checked training replay. It identifies a pair by its position, starting states and ordered weather. A second computation groups the four predictions by history before subtracting schedule changes and checks every label on the same key. [Tests](test_joint_accuracy.py) swap rows and labels separately. A swap of identical labels has no observable effect. The check assumes the underlying trace supplies the correct inputs.

Run `python -B penalties/joint_accuracy.py` and `python -B penalties/test_joint_accuracy.py` from the repository root. Each fold shares training data with other folds. The counts describe these fixed fits. More drift is a larger timing effect on a numerical contrast. It does not establish lower shading accuracy, visible flicker or a change in player experience.
