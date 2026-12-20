# A common rounding threshold can reverse all three comparisons

Under standard eight-bit rounding, raising the interaction penalty increased drift in the frost input, roughness and shading normal. **Moving just the rounding threshold reversed all three comparisons together over 34.53% of the offset range.** All three increased together over 40.33%. Over the remaining 25.14% the directions disagreed or included a tie.

[Design published before the sweep](https://github.com/yuanrui3/rain-and-salt-research/blob/9520559d0578c88b7ae23471c095c0cfaad1db28/offset-sweep/Plan.md) · [Exact offset counts, extrema and means](results.txt) · [Original comparison](../penalties/Path.md)

## What changed?

Each storm pair has two weather histories in opposite orders. We measured how much their difference changed when we moved the time of an intermediate solver update. We compared the root mean square of that drift for two training weights. All predictions, reference coverage, material weights and the 16 surface coordinates stayed fixed.

We rounded predicted frost in code units x using floor(x + u), with a single offset u from zero up to but excluding one. The usual nearest-byte rule uses u = 1/2. Each offset applied to every storm, history, schedule and fit at once. We kept reference coverage unchanged, including its own rounding. This tests a storage convention. The fractions below describe lengths of offset intervals and have no interpretation as probabilities over weather or players.

There are precedents for shifting quantization thresholds. [Jacques, equation 4](https://arxiv.org/pdf/1504.06170#page=6) applies a random translation before uniform quantization in a projected space. [Suresh et al., §5](https://proceedings.mlr.press/v162/suresh22a/suresh22a.pdf#page=5) coordinate random choices across clients for distributed estimation. We use a single deterministic offset across both fits and all four cells, then measure how much of the offset interval gives each ranking. We claim no new quantizer.

## How often did the ordering change?

A positive difference means the model with higher penalty had **more drift**. A negative difference means less. Differences within 10⁻⁹ count as ties. For joint rows, the middle column also includes mixed signs. Percentages are rounded independently.

| Pairs | Channel | Positive | Tied or mixed | Negative |
|---|---|---:|---:|---:|
| All 164 | Frost before coverage | 45.22% | 8.49% | 46.30% |
| All 164 | Roughness | 53.93% | 0.00% | 46.07% |
| All 164 | Normal | 57.36% | 0.11% | 42.54% |
| All 164 | All three together | 40.33% | 25.14% | 34.53% |
| Omit pair 30 | Frost before coverage | 42.39% | 7.77% | 49.85% |
| Omit pair 30 | Roughness | 47.89% | 0.00% | 52.11% |
| Omit pair 30 | Normal | 49.71% | 0.11% | 50.18% |
| Omit pair 30 | All three together | 38.32% | 19.77% | 41.91% |

On all 164 pairs, the two material channels individually showed increased drift over a majority of the range. Neither the input nor the joint result reached that majority. After omitting [pair 30](../penalties/Concentration.md) from scoring, none retained a positive majority. All eight rows contain reversals large enough to survive the grid uncertainty. Pair 30 remains in the primary comparison.

At the standard threshold the higher penalty increased input drift by 0.000317, roughness drift by 0.000109 and normal drift by 0.0000184. Averaging those signed differences uniformly across offsets gives −0.00000427, +0.00000633 and +0.000000728 respectively. The means reflect both sign and size. Even a majority of negative intervals need not imply a negative mean, as the roughness omission shows.

## What this establishes

The reported half-up comparison is reproducible and sensitive to the placement of one shared threshold. It does not by itself establish a stable ranking across rounding conventions. The [continuous comparison](../drift-terms/Results.md) remains separate. No threshold was chosen to improve either model, and we did not change the earlier decision rule or test whether a player could see the differences.

We first rounded the binary inputs to a millionth of a code, then integrated over all 820 constant intervals. The [union bound](Plan.md#numerical-convention-and-interval-guarantee) limits the change in any reported fraction from this preliminary rounding to 0.0656 percentage points on the full set, or 0.0652 after omission. This covers the offset fractions for those inputs. It does not quantify uncertainty across storms.

## Check without the preliminary rounding

A [second calculation](binary.py) used the exact fractions represented by the binary floating point inputs. We formed a single partition containing the breakpoints of those inputs and of the millionth-code grid. For every interval we computed both code arrays by integer division. We then recalculated the material changes with each history's fixed coverage. The arithmetic for deciding where a code changes is exact. The model predictions and material calculations still use floating point.

At least one code differed over 0.01971% of the offset range. The [independent replay](binary.txt) gave a joint increase over 40.32864% and a joint decrease over 34.52767%. Both agree with the main result to two decimal places in percentage points. This check reuses the same predictions and renderer, so it supplies no additional storms.

## Verification

From the repository root with Python and NumPy run

```sh
python -B offset-sweep/test_offsets.py
python -B offset-sweep/test_scan.py
python -B offset-sweep/measure.py
python -B offset-sweep/audit.py
python -B offset-sweep/test_binary.py
python -B offset-sweep/binary.py
python -B offset-sweep/figure.py
```

The [event scan](scan.py) checked every left endpoint and midpoint by integer arithmetic. Full rescoring and a second calculation updating only affected pairs agreed to 10⁻¹² with identical decisions. The [scorer](measure.py) matched the original half-up codes and RMS values and verified integrated squared code drift for each record and subset using an independent variance identity. The [audit](audit.py) checks interval totals, joint bounds and the decisions in the saved report.
