# Ice coverage alone cannot explain the ranking switch

For the same 512 synthetic training pairs, the learned correction gave smaller roughness and normal contrast errors than the coarse solver with one update per block. With eight updates it gave larger errors on both channels. **The switch survives any common reweighting of the three reference coverage groups that retains some active pairs**, provided we preserve relative weights within each group. A sample with only closed pairs gives a tie.

This is a [retrospective check](SupportMixPlan.md) of the [published averages](results.txt). It uses no new model predictions. At the common endpoint, 280 pairs had positive reference coverage on both histories, 42 on one history and 190 on neither. Each prediction uses the same reference coverage as its target. A closed gate returns the same base surface for every method in the [material evaluator](../shelter/check.py). For two closed gates the error in the contrast is zero.

## How far from a tie?

The table bounds learned minus coarse error, **in billionths of each channel’s own units**, conditional on at least one open gate. The last column identifies the group nearest a tie. The bounds include half a unit of rounding uncertainty per printed mean. Normals use Euclidean distance in vector coordinates.

| Calls | Channel | Lower | Upper | Learned error | Nearest group |
|---|---|---:|---:|---|---|
| 1 | roughness | -4865871 | -234363 | lower | one |
| 1 | normal | -656868 | -33970 | lower | one |
| 8 | roughness | 4226358 | 19657919 | higher | one |
| 8 | normal | 589652 | 2424849 | higher | one |

Write p for the share of both-open pairs among active pairs and q for the active share of all pairs. If the two group gaps are b and o, the overall gap is

    q × [p b + (1 − p) o].

The active gap ranges between the two group gaps. At either extreme one group gets all the active weight. Independent rounding allowances expand each gap by one unit in either direction, since each contributing mean here is strictly positive. The bounds are sharp for those separate rounding boxes. They need not be sharp if we additionally impose the rounded pooled means. Multiplying by q can make a gap arbitrarily small, even while its sign stays fixed for q positive.

The [reader](support_mix.py) also checks that every pooled mean could agree with the reported group means at the original counts. After washout all 512 pairs were closed. Both active groups were empty and their conditional errors unavailable. The first version of the independent check mistakenly allowed a full last digit per operand. Its disagreement exposed a factor of two in the test. The primary calculation and design stayed fixed.

## Verification

Run `python -B subdivision/support_mix.py` and `python -B subdivision/test_support_mix.py`. The corrected [check](test_support_mix.py) uses integer half units, tests all corners and checks mixtures in steps of 1/32 including the empty active set. The sign argument covers arbitrary real weights.

These bounds do not address changing which storms receive weight inside a group, predicted masks or different training folds. The [original design](Plan.md) also changes the durations presented to the correction. The [matched-duration comparison](../observations/README.md) addresses a separate question. Neither experiment establishes a visible effect.
