# Keeping every storm but changing who trains each prediction

The original test asks whether increasing the training weight on the interaction between weather order and update timing keeps an earlier event’s effect more stable. Measure the difference in final ice thickness between wet-first and dry-first histories. Move an intermediate update from early to late without changing the weather. The change in that difference is drift. We measure the corresponding change in roughness and shading normals at 16 registered sites.

**The thickness result held in all 32 alternative assignments. The shading result depended on the assignment.** In 18 assignments the higher weight increased both material drifts with eight-bit frost. In the other 14 it decreased both. Holding all storms fixed therefore does not guarantee that a reduction in thickness drift comes at a cost to shading stability.

## What changed

The [original comparison](../penalties/Plan.md) assigned pairs of histories to four folds cyclically within each of ten weather groups. Each model predicts storms in the fold left out of its training data. We reassigned whole pairs within each group, preserving the number of pairs in each group and fold. Each of the 164 pairs still received one prediction per objective for each of the same four weather and schedule combinations. The fitting data and their standardization can change. The features, model seed, reference states and material mapping stay fixed.

The [analysis plan](Plan.md) was written after seeing the original results and before scoring these assignments. Assignment 0 reproduced the original comparison. We excluded it from the 32 counts below. Each entry compares the higher weight (`both`) with the lower weight (`main`). A negative difference means less drift with the higher weight. The three right columns give the signed difference in RMS multiplied by one million. Thickness uses mm before scaling. Normal drift uses vector distance.

| Quantity | Lower | Tied | Higher | Minimum | Median | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| Thickness | 32 | 0 | 0 | −137.97 | −86.95 | −57.10 |
| Eight-bit roughness | 14 | 0 | 18 | −180.91 | +25.07 | +136.04 |
| Eight-bit normal | 14 | 0 | 18 | −27.01 | +3.21 | +22.39 |
| Continuous roughness | 10 | 0 | 22 | −16.62 | +6.28 | +38.00 |
| Continuous normal | 8 | 0 | 24 | −1.94 | +1.01 | +6.07 |

With continuous frost, both material drifts rose together in 22 assignments and fell together in eight. The other two had lower roughness drift and higher normal drift. Removing the rounding of predicted frost therefore leaves examples of both outcomes. This comparison does not identify which changes in the fitted corrections caused the reversals.

[Pairing the same splits across both precisions](Precision.md) shows where the two material comparisons changed together.

## What this changes in the paper

The [single-storm deletion test](../deletion/Results.md) left the surviving storms in their original folds. The new test shows that the material ranking can reverse **without losing a single storm**. The original increase remains a counterexample to any guarantee that more stable thickness gives more stable shading. It is weak evidence for expecting the same cost under other training splits.

These are 32 partitions of the same previously inspected synthetic sample. They supply no new weather observations. Their counts cannot estimate the frequency of a reversal in future weather. A model that forgets the history altogether could have zero drift. This test does not score accuracy, overturn the original failed decision rule or measure visible differences.

### Why repeat the split?

[Krstajic and colleagues](https://doi.org/10.1186/1758-2946-6-10) showed how fold choices affect estimates of prediction performance in regression and classification. Here we fixed the two objectives and assessed the sign of their difference in drift without selecting a model. [Bengio and Grandvalet](https://jmlr.org/papers/v5/grandvalet04a.html) explain how overlapping samples induce error correlations in cross-validation. Their theorem concerns variance estimation for cross-validation. Our narrower reason for withholding a storm-level frequency is that each reassignment scores exactly the same 164 storms.

## Reproduction

From the repository root run the following with the CPU environment in the [README](../README.md).

```sh
python -B fold-choice/score.py
python -B fold-choice/summary.py
python -B fold-choice/audit.py
python -B fold-choice/test_report.py
```

The [main calculation](score.py) compares projected and augmented least squares, checks packed bytes, and evaluates RMS in two orders. The [partition checks](splits.py) reconstruct every rank by counting smaller keys. The [table reader](summary.py) checks the [165 archived rows](scores.txt) and rejects six deliberate changes. The [additional replay](audit.py) reconstructs the groups from dry-first histories and deals the original labels to the reordered storms. It runs the original full cross-fit on all 33 assignments and verifies the [seven summaries](summary.txt) from per-pair fields. These checks share the training generator, physical solver and neural material. They can detect mistakes in assignment, refitting and aggregation but provide no independent observation of ice.
