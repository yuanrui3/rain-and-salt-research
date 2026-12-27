# A correct RMS can hide large errors at individual sites

On four synthetic fields, 15-bit intensities recovered the RMS drift of the normal contrast to within 10% in all four cases. The underlying vector errors were still as large as **37% of the reference RMS** when measured across sites. At 17 bits the worst vector error was 10.026%, narrowly failing the same criterion. At 18 bits all four passed.

These depths refer to linear diffuse responses under the [three-light ring](PanelQuant.md). They do not prescribe screen precision, game texture formats or camera settings. If the normals are available directly, measure the drift before projecting or rounding. When both normals must be retained, a [paired code](PairStorage.md) needed fewer bits than independent storage on these fields.

## Two ways to compare the same fields

At a registered site let d be the wet-first minus dry-first normal contrast on the early schedule minus that on the late schedule. Let e be the analogous vector after decoding rounded endpoint intensities. Write R for root mean squared Euclidean length over 2,624 sites. The tests are |R(e)/R(d)−1| and R(e−d)/R(d). The first cannot exceed the second by the reverse triangle inequality. The converse fails because lengths lose direction and pooling loses site identity.

| Linear bits | Largest relative RMS deviation | Largest relative vector error |
|---|---:|---:|
| 14 | 23.60% | 67.66% |
| 15 | 7.32% | 37.45% |
| 16 | 2.26% | 19.68% |
| 17 | 0.54% | 10.03% |
| 18 | 0.18% | 5.17% |
| 19 | 0.04% | 2.60% |
| 20 | 0.02% | 1.30% |

No lower tested depth passed either criterion across all four fields. The sign of R(e) for the both arm minus R(e) for main agreed with the reference at every tested depth for byte frost. For continuous frost the sign reversed only at 11 bits, from +0.000001846 to −0.000001138. Correct ordering alone is a weak check.

The [initial plan](NativeDepthPlan.md) tested 8–16 bits. The [extension](DepthBoundPlan.md) followed inspection of those results. For n=2^b−1 intervals, each of four endpoints contributes at most 1/(2n) per lamp. The three-lamp error vector has length at most 2√3/n. The inverse amplifies by at most 2/√3, so absolute drift error is bounded by 4/n. Dividing by the smallest reference RMS gives a sufficient 20 bits. The bound is conservative. See the [direct solve](native_depth.py), [integer replay](depth_bound.py), [initial scores](native-depth.txt) and [extended scores](depth-bound.txt).

## Averaging thresholds

Averaging M midpoint thresholds in each byte interval rounds to the nearest multiple of 1/(255M), with exact ties rounded down. The identity follows by counting thresholds strictly below the fractional part. At M=128 that gives 32,640 intervals, slightly different from 32,767 at 15 bits. The worst vector error was 37.57%.

On the [planned grid](PhaseBudgetPlan.md) of powers of two, only 128 and 256 passed the RMS test across all fields, for both midpoint placement and a uniform shift shared within a grid. Shifting a grid gives stochastic rounding on the finer grid because at most one threshold count is uncertain. Independent repetitions instead divide the [single-draw variance](PanelPhase.md) by M. For expected squared drift within 1.21 times the original, each field requires M at least its added variance divided by 0.21 times its original squared drift. The largest rounded-up count was 760. Randomized results take the square root after expectation. See [all counts](phase-budget.txt), the [calculation](phase_budget.py) and [checks](test_phase_budget.py). All comparisons reuse training pairs and concern measurement fidelity.
