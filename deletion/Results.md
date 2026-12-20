# One storm can change the scores of other storms

**The eight-bit result survived removing each storm from scoring with the fits fixed. It failed in 38 of 164 deletions when we also removed the storm from training.** Both procedures scored exactly the same 163 remaining weather pairs in each comparison. The fitted corrections for three of the four folds could change.

[Plan published before refitting](https://github.com/yuanrui3/rain-and-salt-research/blob/ebbd93236c5f44c6237f9549918fd972d75bdee2/deletion/Plan.md) · [All 820 channel comparisons](scores.txt) · [Transitions, extrema and every failing index](summary.txt) · [Original omission analysis](../penalties/Concentration.md)

## What survived?

In the original comparison, increasing the interaction weight reduced the sensitivity of the thickness response to the update schedule. Roughness and normal responses became more sensitive. We counted deletions preserving all three directions together.

| Frost input | Removed from scoring | Removed from scoring and training |
|---|---:|---:|
| Eight-bit | 164 of 164 | 126 of 164 |
| Continuous | 163 of 164 | 162 of 164 |

Thickness drift fell in every deletion. With eight-bit frost, roughness drift changed from an increase to a decrease in 36 comparisons. Normal drift did so in 27. Both reversed together in 25. There were no ties. With continuous frost the two material increases reversed together when removing either pair 30 or pair 106. Only pair 30 reversed them when the fits stayed fixed.

![Refitting changed the sign of 36 roughness comparisons and 27 normal comparisons with eight-bit frost. It changed one of each with continuous frost.](deletion.svg)

These are overlapping stress tests on 164 previously examined synthetic pairs. The counts describe the sensitivity of this fitted comparison. They cannot estimate how often an effect occurs in independent weather. Neither the [original failure against the physical solver](../penalties/README.md) nor the test of absolute accuracy changes.

## Which part of removing a pair mattered?

D is the higher weight’s RMS drift minus the lower weight’s RMS drift. Negative values mean less sensitivity to timing. We remove each pair from scoring first, then remove its training contribution while leaving the scored cases fixed. All columns below give D multiplied by one million. Thickness uses millimetres before scaling. The other channels use the material’s own units. Pair indices start at zero after selecting eligible storms.

| Pair | Channel | All pairs | Scoring only | Also training |
|---:|---|---:|---:|---:|
| 30 | Thickness | −100.792 | −99.569 | −98.585 |
| 30 | Eight-bit roughness | 109.310 | 113.440 | 141.615 |
| 30 | Eight-bit normal | 18.405 | 19.219 | 18.023 |
| 30 | Continuous roughness | 10.369 | −2.629 | −1.336 |
| 30 | Continuous normal | 1.846 | −0.372 | −0.144 |
| 37 | Eight-bit roughness | 109.310 | 112.116 | −149.999 |
| 37 | Eight-bit normal | 18.405 | 18.759 | −21.944 |
| 106 | Continuous roughness | 10.369 | 10.401 | −27.964 |
| 106 | Continuous normal | 1.846 | 1.852 | −4.230 |

Pair 30 was identified in the earlier study. We selected 37 and 106 for illustration after the audit because their removal gave the largest downward changes from refitting for both material channels at the respective precisions. In these examples, scoring alone would miss the reversals. The calculation includes changes to feature standardization and fitted coefficients together. It cannot separate their effects.

## Reproduce and check

Run from the repository root with assertions enabled.

```sh
python -B deletion/partition.py
python -B deletion/refit.py
python -B deletion/summarize.py
python -B deletion/rebuild.py
python -B deletion/test_report.py
python -B deletion/figure.py
python -B deletion/test_figure.py
```

The [partition check](partition.py) reconstructs folds independently and tests exclusions. The [refits](refit.py) keep the original assignment, coverage, network, storm order and random feature draws. For all 984 changed fits, two ridge formulations must agree to 10⁻⁹ in corrections and give identical packed bytes. A separate check physically removes the rows before calling the original training routine for the first pair of each fold and indices 0, 30 and 163. It compares predictions, codes, RMS values and signs.

A [full replay](rebuild.py) also recomputes all 164 deletions with the original six objectives and checks all 1,640 full-deletion RMS values and 820 directions. It uses the same solver and data, with separate row selection and score aggregation.

The [second reduction](summarize.py) recomputes all scores for the fixed predictors, checks the two increments in D and rejects six corrupted reports. The [summary](summary.txt) lists the nine transitions per channel in row order L, T, H for scoring alone and column order L, T, H after retraining. The letters mean lower drift, a tie within 10⁻⁹ or higher drift. The final columns identify the extreme additional changes due to refitting. The [table check](test_report.py) verifies the displayed counts and examples. The [figure check](test_figure.py) reconstructs all 656 lines from the two RMS values for each condition.
