# The three rankings disagree between the two published weights

With continuous frost, the three normal scores [agree at the two tested endpoints](Results.md). All three favor the higher training weight when pair 30 is omitted from scoring. All three favor the lower training weight when that pair has its original share of 1/164. **They switch at different points between those endpoints.** This is a sensitivity calculation using the original fits.

| Share of pair 30 in the score | Fixed chord E | Transported chord C | Transported arc A |
|---|---|---|---|
| 0% | Decrease | Decrease | Decrease |
| 0.095744934077% | Increase | Decrease | Decrease |
| 0.095893720924% | Increase | Increase | Decrease |
| 1/164 of total weight | Increase | Increase | Increase |

Each entry describes the change in RMS drift when the training weight increases. At the first interior share, changing the frame alone reverses the ranking. At the second, changing from chord to arc after aligning the frames reverses it. Both interior comparisons clear the original absolute tolerance of 10⁻¹² in the respective units, including uncertainty from printing. The geometric intervals overlap at both shares. They correctly leave the arc ranking undecided there. With eight-bit frost, the higher weight increases drift under all three scores throughout the interval.

## How to reproduce the crossings

As in the [lamp analysis](CapArea.md), retain equal weights for the other 163 pairs. Let p be the fraction of total weight assigned to pair 30. Let F and O be a reported RMS with the full and omitted samples. The squared score is

    (1 − 164p) O² + 164p F².

Subtract the two squared scores. Their difference is affine in p, and its sign agrees with the RMS difference. This applies separately to the two geometric interval endpoints because those endpoints were also pooled by averaging squares.

| Continuous frost comparison | Lower crossing bound (%) | Upper crossing bound (%) |
|---|---:|---:|
| Upper bound for higher weight vs lower bound for lower weight | 0.091799937798 | 0.091799937851 |
| Fixed chord | 0.095599711464 | 0.095599711517 |
| Transported chord | 0.095890156637 | 0.095890156690 |
| Transported arc | 0.095897285158 | 0.095897285211 |
| Lower bound for higher weight vs upper bound for lower weight | 0.099409430947 | 0.099409431000 |

The brackets enclose algebraic equalities. They do not include a decision tolerance. We applied the tolerance separately to the interior examples. The extra digits locate a narrow numerical effect. They do not estimate the prevalence of a storm, the accuracy of a fit or a perceptible change in an image.

[Plan](FrameSharePlan.md) · [Rational interval calculation](frame_share.py) · [Decimal check](test_frame_share.py) · [Results](frame-share.txt). Each [archived RMS](results.txt) is bracketed by half its last printed unit before squaring. Both calculation paths yield the same brackets. The check reconstructs pair 30's contribution from the two RMS values and enumerates all rounding endpoints. Share integers in the output are in units of 10⁻¹⁴ of total weight. Signs are in E, C, A, upper comparison and lower comparison order. Interior rows show the signs at the midpoint and at the displayed share.
