# One light at a time or several lights together?

The [higher penalty](PatchDrift.md) gave greater squared lighting drift in 25 of 33 individual directions. The other eight, all at 60° from vertical, fell inside the prespecified ±10⁻¹² tie band. No simultaneous mixture of two tested lights produced a strict reversal under that rule. The smallest raw difference was negative but still inside the band.

| Equal weights over | Random single direction | Simultaneous mixture |
|---|---:|---:|
| All 33 directions | 9.344 × 10⁻⁴ | 2.626 × 10⁻⁵ |
| All except overhead | 1.054 × 10⁻⁶ | 1.219 × 10⁻⁷ |
| 5° ring | 4.198 × 10⁻⁶ | 2.123 × 10⁻⁶ |
| 15° ring | 1.670 × 10⁻⁸ | 1.254 × 10⁻⁸ |
| 30° ring | 1.342 × 10⁻¹⁰ | 1.202 × 10⁻¹⁰ |
| 60° ring | −5.425 × 10⁻¹³ | −4.954 × 10⁻¹³ |

Both columns measure higher minus lower mean squared drift on the 164 training storms and 16 registered sites. We used floating neural outputs throughout. For a randomly chosen direction we squared each drift before weighting. For simultaneous illumination we added weighted responses before squaring. Signed changes can cancel in the latter calculation. Total directional strength is one.

## Searching the two-light mixtures

For each predictor form a matrix X with one row per storm and site. Each column holds the signed schedule change of the weather contrast for one light. Subtract the lower predictor's XᵀX from the higher predictor's and divide by 2,624 to get Q. For weights p the two columns above use the weighted diagonal of Q and the quadratic form pᵀQp respectively.

Along each of 528 two-light segments the latter is a quadratic. Checking the endpoints and any interior minimum gave −8.139 × 10⁻¹³ for lights 6 and 29, with weight 0.00016547 on light 6. The random-source difference at those weights was positive, 1.140 × 10⁻⁹. Restricting to strictly positive individual differences gave a minimum of 7.741 × 10⁻¹¹ at lights 4 and 20. No pair had two strictly negative individual differences. A separate calculation interpolated each quadratic from its endpoints and midpoint and directly mixed the responses at the selected weights.

We have no minimum over arbitrary mixtures of three or more lights. Neither the direction set nor its weights estimate real outdoor illumination.

[Plan](PatchMixturePlan.md) · [Calculation](patch_mixture.py) · [Independent check](test_patch_mixture.py) · [Results](patch-mixture.txt)

Single rows contain light ID and squared difference in the sense of the table. Group rows list higher and lower simultaneous RMS followed by both table metrics. Extremum rows first give the two light IDs and weight of the first. Light 0 is overhead. The four rings follow in order with azimuth increasing from 0° by 45°. An [eight-light witness](PatchCone.md) crosses the threshold.
