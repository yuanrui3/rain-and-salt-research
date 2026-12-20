# Lower average error even when the network never wins all four comparisons together

The [earlier experiment](Results.md) found a way to pair horizontal and vertical shifts so that the neural material had **zero probability of winning all four comparisons at once**. Under that very pairing it had **lower expected squared error on every comparison**. The distinction matters when judging a rendering model against a reference that may be slightly misaligned.

A simultaneous win asks whether the same shift favours one method on every channel and time. Mean error also counts how large each advantage or disadvantage is. The network can lose on different channels for different shifts and still have smaller average errors throughout.

![Expected reductions in squared error compared with the table, relative to independent shifts. All four uncertainty intervals stay to the right of a tie.](means.svg)

## What could change the ranking?

We kept the same synthetic stamp, 165 sites, two times and two material channels. Each reference shift applies to both branches and all four measurements. Each coordinate is uniform between −2.5 and +2.5 mm. We varied only how the two coordinates occur together. The [design](https://github.com/yuanrui3/rain-and-salt-research/blob/2978be096ffc283b9f543c3778f5a00e2cfa578b/registration-law/Risk.md) was public before computing these means. The underlying material scores and joint win probabilities were already known.

* **Independent fair signs.** With any dependence between shift magnitudes, the exact extremes for each channel stayed strictly negative in neural minus table units. The two magnitude rows below attain all the extrema. No comparison reversed or tied.
* **Any dependence.** The bound on the largest possible change from the independent mean was less than 24% of its absolute value on each comparison. Even arbitrary dependence, including all probability concentrated on a curve, could not reverse a mean or produce a tie. This bound need not be attainable.
* **A common law.** All thirteen listed cases favour the network on all four means. None favours the table on all four means. Perfect registration still favours the table on all four pointwise errors. An offset fixed at zero has different marginals and is outside this calculation.

## Expected differences

Negative numbers favour the network. Columns give mean squared error differences in the signed stamp effect for roughness and for the three normal components together, at 8 and 12 seconds. We keep units separate. The final column gives the [previous interval](results.txt) for the probability of **the named method** winning all four simultaneously under that assignment. A dash means that this column does not apply. Values are rounded for display, with all decisions made from [exact fractions](expected.txt).

| Law | Roughness 8 s | Normal 8 s | Roughness 12 s | Normal 12 s | Four means | Joint probability |
|---|---:|---:|---:|---:|---|---|
| independent | -2.432700e-07 | -6.371146e-07 | -2.539506e-07 | -1.475843e-06 | neural | – |
| opposite_magnitude | -2.652065e-07 | -6.475434e-07 | -2.621047e-07 | -1.506799e-06 | neural | – |
| same_magnitude | -2.213335e-07 | -6.266857e-07 | -2.457965e-07 | -1.444887e-06 | neural | – |
| same_signed | -1.991572e-07 | -6.502219e-07 | -2.449744e-07 | -1.469823e-06 | neural | – |
| opposite_signed | -2.435098e-07 | -6.031494e-07 | -2.466186e-07 | -1.419951e-06 | neural | – |
| neural.any.low | -2.008390e-07 | -6.752112e-07 | -2.520491e-07 | -1.504402e-06 | neural | 0 to 0 |
| neural.any.high | -2.069429e-07 | -6.508559e-07 | -2.444226e-07 | -1.481540e-06 | neural | 123/256 to 123/256 |
| neural.fair_signs.low | -2.463906e-07 | -6.385981e-07 | -2.551105e-07 | -1.480247e-06 | neural | 53/256 to 53/256 |
| neural.fair_signs.high | -2.228263e-07 | -6.273954e-07 | -2.463514e-07 | -1.446994e-06 | neural | 11/32 to 11/32 |
| table.any.low | -1.991626e-07 | -6.502208e-07 | -2.449756e-07 | -1.469825e-06 | neural | 0 to 0 |
| table.any.high | -1.991589e-07 | -6.502222e-07 | -2.449749e-07 | -1.469825e-06 | neural | 0 to 1/128 |
| table.fair_signs.low | -2.213357e-07 | -6.266867e-07 | -2.457973e-07 | -1.444890e-06 | neural | 0 to 0 |
| table.fair_signs.high | -2.213348e-07 | -6.266863e-07 | -2.457970e-07 | -1.444889e-06 | neural | 0 to 1/128 |

The magnitude rows use independent fair signs. Opposite magnitudes sum to one in normalized units. The signed rows use Y = X or Y = −X. The remaining rows use the previously published low and high assignments, sampling uniformly within each paired rectangle. The names describe the optimization objective in the earlier study. They need not minimize or maximize mean error.

## Verification and scope

We reproduced the original paired fields and scaling, omission checks, null ties, area report and eight assignment checks before scoring. Quadrant midpoints reproduced the independent means. Simpson integration along line segments recovered the four singular cases. For every assigned rectangle, the average at the four corners equalled the centre value. Every integrated result matched the independent mixed-moment formula exactly.

These are small differences in synthetic material errors. The coordinate distributions are assumptions. Neither the sign nor its robustness establishes a visible difference, natural ice behaviour or an advantage with real camera motion.

From the repository root, after the [original checks](Results.md#checks-and-scope), run

```sh
python -B registration-law/test_risk.py
python -B registration-law/test_quadrature.py
python -B registration-law/test_expected.py
python -B registration-law/expected.py
python -B registration-law/check_expected.py
python -B registration-law/risk_figure.py
```

The two outputs to compare byte for byte are the [expected error report](expected.txt) and [figure](means.svg). The complete reproduction checks both.
