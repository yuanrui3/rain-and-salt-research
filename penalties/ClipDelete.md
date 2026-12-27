# No single weather pair removes the high-gain reversal

Between gains 60 and 64 inclusive, higher training weight gave larger mean squared contrast error after **every single-pair deletion**. This holds throughout the interval, including between changes in which readings saturate. We deleted one whole weather pair from scoring at a time. All models and predictions stayed fixed.

For the same 15° panel as the [full comparison](ClipCrossing.md), all 164 deletions gave a positive higher-minus-lower difference at gain 60 and all 164 gave a positive difference at gain 64. Every deletion remained strictly positive throughout. None were uniformly negative or changed sign.

| Extreme over gains and deletions | Deleted pair (zero-based) | Gain | Difference in mean squared error |
|---|---:|---:|---:|
| Minimum | 94 | 60 | 1.08613 × 10⁻⁹ |
| Maximum | 11 | 60 | 5.37202 × 10⁻⁹ |

The denominator was 41,728 remaining cells, from 163 pairs, two schedules, sixteen sites and eight lamps. These differences are in squared signal units. They do not measure perceptual importance.

## Checking all gains

Write the clipping ceiling as the reciprocal of gain. Between two consecutive clipping thresholds, each history contrast error is affine in the ceiling. Each pair contributes a quadratic to the difference of squared errors. We subtracted that pair’s coefficients from the pooled coefficients over each of 628 intervals. A quadratic on a closed interval attains both extrema at the endpoints or at an interior stationary point. Checking only the two gains at the ends of the whole range would miss both changes of polynomial and possible interior extrema.

The [calculation](clip_delete.py) checks the sum of all pair coefficients on every interval. It independently sums capped errors at the two gain limits for every deletion and checks the reported extrema by direct recomputation. Integer and rational arithmetic are exact conditional on the computed binary64 inputs.

[Plan](ClipDeletePlan.md) · [Output](clip-delete.txt). Run `python -B penalties/clip_delete.py`. Endpoint counts give positive, negative and tied comparisons. Uniform counts give strictly positive throughout, strictly negative throughout and all others. Pair identities use the original array order.

These are dependent sensitivity checks on one selected interval. They do not measure what happens after refitting, on unseen storms or on a physical sensor.

[Joint deletions](ClipBreak.md) give the minimum number of pairs needed to change the ranking.
