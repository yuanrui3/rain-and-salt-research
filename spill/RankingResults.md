# Which roughness laws preserve the ranking?

**Across all 164 synthetic storm pairs, every quadratic response in the tested family gave more roughness drift to the predictor trained with the higher interaction weight.** This held for continuous and eight-bit frost. It also held when each of the 16 registered sites had its own fixed curve.

One omission changed the conclusion. When pair 30 was excluded from scoring, two increasing curves could give opposite rankings with continuous frost. The eight-bit ordering held throughout the family.

[Design published before computing the new moments](https://github.com/yuanrui3/rain-and-salt-research/blob/3be7e188d7c8db026cc046407f64cd5fba7ab144/spill/RankingPlan.md) · [Coefficients, extremal ratios and all 16 witnesses](ranking.txt) · [Original results](../penalties/Path.md)

![The normalized difference stays positive on three panels. With pair 30 omitted and continuous frost, the curve crosses zero near 0.915.](ranking.svg)

## What is being ranked?

Each storm provides the same two weather histories under two update schedules. For each predictor, take wet-first minus dry-first roughness on each schedule, then subtract early from late. We compare the root mean square of that signed difference across storms and sites. The higher weight penalizes a change in the state contrast across schedules during training. More drift means less stability under that schedule change. It does not tell us which prediction is more accurate.

We held the physical predictions and reference coverage fixed. At each site replace the learned correction with an affine function of frost f that stays inside the original clamp. With coverage m, roughness then takes the form

    0.09 + m f ((1−f) A + f B),    0.18 ≤ A,B ≤ 0.66.

The base response has A = B = 0.42. The shape parameter k = B/A − 1 ranges from −8/11 to 8/3. A nondecreasing response requires k ≥ −1/2. The guarantee applies only to this quadratic family.

## Why a continuum of laws is testable

Write X and Y for the signed differences of m f and m f². At a fixed site the difference in roughness is A(X+kY). The higher-minus-lower difference in **mean squared** drift is therefore A²Q(k) for one quadratic Q. Its sign also determines the ordering of the RMS values. Each site receives the same four scalar inputs for a storm, so Q is shared. A positive minimum suffices even if the sites use different A and B. A negative value can be realized by using its law at every site.

The table shows Q multiplied by 10⁹. The “full” family allows any admissible A and B. Extrema concern the normalized polynomial. They need not maximize the absolute difference in RMS. We used unrounded values for the sign test.

| Pairs | Frost | Family | Minimum | Maximum | Sign |
|---|---|---|---:|---:|---|
| All | continuous | monotone | 21.572 | 226.721 | positive |
| All | continuous | full | 18.788 | 226.721 | positive |
| All | byte | monotone | 486.440 | 3496.368 | positive |
| All | byte | full | 376.925 | 3496.368 | positive |
| Omit 30 | continuous | monotone | -12.197 | 74.905 | mixed |
| Omit 30 | continuous | full | -12.197 | 74.905 | mixed |
| Omit 30 | byte | monotone | 489.424 | 3517.818 | positive |
| Omit 30 | byte | full | 379.237 | 3517.818 | positive |

## Two increasing curves after the omission

For continuous frost with pair 30 omitted, the minimum on the nondecreasing interval occurs at k ≈ −0.132584. Taking A = 0.66 and B ≈ 0.572495 there, RMS drift falls from 0.000441215 to 0.000435153 with the higher weight. At k = 8/3, A = 0.18 and B = 0.66, it rises from 0.000286877 to 0.000291076. These small changes have opposite signs.

After scoring, we located the crossover to interpret the plot. Both arithmetic paths put it strictly between 0.9149 and 0.9150. The polynomial is convex and negative at the left endpoint, so only one root lies in the allowed interval. This is an algebraic boundary on the same data.

## Checks and limits

Both input reconstructions agreed on all eight classifications. We checked the archived reference masks and broadcast inputs at all 16 sites. The continuous inputs agreed within 10⁻¹² and the bytes agreed exactly. The original gated and base RMS values were reproduced within 10⁻¹⁰. We recovered each polynomial both from moments and from direct predictions at three ratios. Sign checks used stationary points and a separate discriminant test. Rational arithmetic begins after forming each floating-point input.

Run `python spill/test_ranking.py`, `python spill/ranking_check.py`, `python spill/test_ranking_report.py`, `python spill/report_ranking.py`, `python spill/audit_ranking.py` and `python spill/test_ranking_text.py` from the repository root. Render the plot with `python spill/ranking_figure.py`.

The inputs and pair 30 sensitivity were known before this analysis. Pair 30 remained in the fitting procedure. These bounds say nothing about held-out storms, changes to coverage, shading normals, rendered appearance or physical accuracy. A new set of predictions would require its own sign check.
