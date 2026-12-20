# When the light history can vary from one site to the next

A single balanced lighting schedule preserved the forecast advantage of the arrival frost reading. **All 12 forecast rankings could reverse** when we let every site on every night choose its own mixture of the same lights. All 12 comparisons of the two materials also admitted a reversal, including the four with replay states.

We used the errors themselves to choose the most favorable and least favorable mixtures for each comparison. This is a stress test. The extrema need not occur together, arise from a single camera path or be achievable by an actual temporal filter.

[Design and derivation](Mixtures.md) · [All 24 intervals](mixtures.txt) · [Calculation](mixtures.py) · [Independent audit](audit_mixtures.py)

## What changed?

The [earlier test](Order.md) paired every light with one other light, used every light equally often and shared that assignment and one blend weight across the whole test. Here a site on a given night can use any nonnegative weights summing to one within its light group. The weights may change between sites and nights. The same weights still apply to both weather orders, parking and defrost, both methods and their reference at that site.

The target is the shaded interaction between weather order and defrost. Each score is the mean absolute error in that interaction across all 512 training nights and 64 registered probes. For the forecasts, the gap is the score with the four-bit arrival reading minus the score without it. Negative favors the reading.

| Example using the analytic material and a 2 s replay | Instantaneous gap | Lowest attainable gap | Highest attainable gap |
|---|---:|---:|---:|
| Eight lights in plane | −0.026069 | −0.063814 | +0.012230 |
| Four lights outside | −0.026698 | −0.057267 | +0.003710 |

The instantaneous score averages errors under separate lights. It does not average the light intensities first. For every comparison the attainable range contained the previous sampled extrema and extended across zero. No positive tolerance for additional differences between branch weights follows from the [specified bound](Mixtures.md). Its reported distance is zero even though the range coefficient C is positive. A reversal is already possible with matched branch weights.

## How can a mixture alter the ranking?

Suppose one method has signed errors (1, 1) under two lights and the other has (−2, 2). The first is closer under both separate lights. Under an equal mixture, the second method's errors cancel. For any pair of methods, a worst case at one site needs at most two lights. We searched pure lights and the two-light combinations that cancel one method's signed error. We then reconstructed both extremes from the original four branch images.

This design changes the sharing of light histories, the balance of light use and the number of possible input frames together. It does not isolate which relaxation was essential. Nor does it show that arrival readings usually hurt or that a particular material looks better to a viewer.

## Reproduction

From the repository root run `python -B display/test_mixtures.py`, `python -B display/mixtures.py` and `python -B display/audit_mixtures.py`. The optimizer checks its constructed values against independent upper bounds at every site. The audit uses the same predictions, evaluates illumination using angles, recomputes crossings from two-by-two determinants and checks feasibility of the upper bounds. It checks all 120 reported numerical fields across the 24 comparisons. The small fixtures include exact rational examples and cases where the perturbation bound is attained.
