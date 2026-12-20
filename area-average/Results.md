# Matching the measurement area reversed all four material rankings

**None of four neural advantages survived.** When we averaged the reference over a 5 mm square and compared it with point predictions, the neural material beat the fitted table in both channels at both times. When we averaged predictions and reference over the same square, the table won all four. In fact, it won at every matched width from a point to 10 mm. Both methods always beat dropping the contact effect at the two active times.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/1883a849916c2e2e63a92e3f8230375aadd47bbe/area-average/Plan.md) · [Exact differences, coefficients and roots](results.txt)

![Four comparisons change from a table advantage to a neural advantage at different widths when only the target is averaged. All four retain a table advantage under matched averaging.](width.svg)

## What changed?

We kept the synthetic stamp, wash, underlying surface, material parameters, grid and scoring sites fixed. At each site we measured the change caused by the stamp, subtracting the unstamped branch. A model's error is the mean over 165 sites of squared distance from the target change. We compare roughness and the three components of the shading normal separately, summing over the vector components. A positive gap means the neural material has higher error. A negative gap favours the neural material.

| Time | Channel | Neural minus table, reference alone averaged at 5 mm | Both averaged at 5 mm | Tie width with reference alone averaged (mm) |
|---|---|---:|---:|---:|
| 8 s | Roughness | −2.43270e−7 | +1.01740e−7 | 1.95362 |
| 8 s | Normal | −6.37115e−7 | +2.58592e−8 | 0.27601 |
| 12 s | Roughness | −2.53951e−7 | +2.59649e−8 | 0.70424 |
| 12 s | Normal | −1.47584e−6 | +7.52473e−9 | 0.04295 |

With reference-only averaging, the table won below each tie width and the network won above it. Each row had just one tie. With matched averaging there were no ties at either active time. All methods tied throughout at 2, 14 and 16 seconds, including after removal and record eviction.

## Why the earlier result still holds

The [independent shift means](../registration-law/Means.md) agree exactly with the third column before rounding. For fixed predictions, the variance of the translated target contributes the same amount to both squared errors. It cancels when we subtract them. The error gap therefore equals the gap against the mean target, which here is the field averaged over a square. This equivalence holds for the gap. It does not identify the individual errors.

Averaging the predictions as well changes the question. It asks how accurately each material predicts the same spatial measurement as the reference. In these data, changing the extent of the prediction alone was enough to reverse the ranking. A useful control for a material benchmark is to report the spatial support of each prediction and reference, then repeat the comparison on common support.

## Verification and limits

For each width in grid spacings, the square average of a bilinear field is quadratic in width. The [calculation](average.py) uses exact integers for the sampled binary values before subtracting branches. Factoring the difference of squares gives a polynomial of degree at most four for matched averages and at most two when only the reference is averaged. The [root check](isolate.py) counts roots with Sturm sequences and bounds signs between them with Bernstein coefficients. Each recorded bracket is no wider than 2⁻²⁴ spacings. The coefficients in the report run from constant to highest power. A zero sign denotes an identically vanishing polynomial.

At five widths the [independent calculation](quadrants.py) integrated the two branches separately by quadrant midpoints. A second integration used composite Simpson weights for the individual squared losses before subtraction. All exact comparisons agreed. The point scores recovered the earlier registration check. Method exchange negated every polynomial and branch exchange preserved it.

These comparisons use a single constructed film on a flat surface, fixed masks and a prescribed interpolation rule. A mean normal vector is a component measurement in a common frame. We do not renormalize it or simulate light transport. Real cameras integrate radiance. The small differences here establish neither visible quality nor a general advantage for tables.

## Reproduce

From the repository root run `python -B area-average/test_isolate.py`, `python -B area-average/test_average.py`, then `python -B area-average/average.py` and compare stdout with [results.txt](results.txt). Run `python -B area-average/check_report.py` to verify the table and signs. Recreate [the figure](width.svg) with `python -B area-average/figure.py`. The [follow-up](ToleranceResults.md) bounds how closely the two widths must agree.
