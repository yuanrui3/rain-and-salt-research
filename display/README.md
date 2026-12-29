# The better material in each frame can lose after averaging

Under two opposite lights at elevation component 5/13, the candidate with the wrong highlight width (W) beat the candidate with flat normals (N) in each frame separately. Giving the frames equal weight reversed the result, even though we filtered the reference identically.

| Scored image | N mean absolute error | W mean absolute error |
|---|---:|---:|
| Current +y | 0.131378 | 0.056542 |
| Previous −y | 0.131378 | 0.056542 |
| Equal blend | 0.021173 | 0.047852 |

The two lights exchange which tilted branch is brighter. Opposite residuals can cancel before the absolute value is taken. Averaging the two **scores** instead would preserve W's advantage. This example is the first case in [design order](Plan.md) with one strict winner in both frames and a reversal inside the weight range.

## All light pairs

| Previous weight | N wins | W wins | Ties | Reversals from current | Current lights giving either winner |
|---|---:|---:|---:|---:|---:|
| 0 | 9 | 72 | 0 | 0 | 0 |
| 1/4 | 24 | 57 | 0 | 15 | 5 |
| 1/2 | 35 | 46 | 0 | 30 | 9 |
| 3/4 | 24 | 57 | 0 | 25 | 9 |

Each row covers the same 81 ordered pairs. The final column counts how many of the nine current lights permit opposite decisions just by varying the predecessor. The [exact report](results.txt) includes the first sampled reversal and its scores.

Over the continuous weight range, 46 pairs admitted a strict reversal. For 30 of those the same candidate won both individual frames. The lowest boundary was 2104762/39869023 (about 0.05279), for current 3/5 along +x and preceding 4/5 along +y. The boundary itself is a tie. It is specific to these lights, models and metric.

The four sampled weights detected reversals for 35 distinct pairs. They [missed 11 others](crossing_support.txt), including eight pairs where the winner agreed at both endpoints. The three other pairs reversed only beyond the last sampled weight of 3/4. The counts are a union across weights. Adding the four row counts would count some pairs more than once.

For an independent check, each sum of two absolute errors is the maximum of four signed sums. The original winner loses wherever one of its signed sums exceeds all four signed sums of its competitor. Intersecting those four strict inequalities gives an interval of weights. Taking the union across the original winner’s four signed sums identifies every strict reversal. Run `python -B display/crossing_support.py` from the repository root to list the missed pairs and their first boundaries.

A [separate test of repeated lighting](Settling.md) holds the new light fixed and varies where rounding occurs. With integer feedback, an extreme initial history changed the winner even after 64 draws. Starting from the specified common lighting histories ruled out that reversal.

## Reproduction and scope

Run `python -B display/study.py` and `python -B display/verify.py` from the repository root. The exact calculation splits the weight range at residual zeros and score crossings. A separate check uses the upper envelope of four signed sums per candidate. Repeated illumination, a common black predecessor and a perfect candidate passed their controls. The geometry test also checks an artificial double reversal, detects a missing boundary and retains a full interval of ties.

For instantaneous material accuracy, score linear images before temporal processing. Report filtered appearance separately with the predecessor specified. These are constructed materials at one site under a linear blend. No result estimates an engine history weight, the prevalence of artifacts or a learned model's quality.
