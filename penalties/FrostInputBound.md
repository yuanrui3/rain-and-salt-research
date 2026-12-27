# A global rounding bound certified only pairs with no ice coverage

Could we predict which drift rankings survive rounding without first rendering the rounded inputs? On 97 synthetic storm pairs with a strict continuous ranking in at least one channel, a global derivative bound certified **zero joint rankings** at sixteen bits. Of the 164 total pairs, all 63 joint successes had zero coverage throughout. A [local bound](FrostLocal.md) recovered some of the missed cases.

## What the global test knows

The test uses continuous frost outputs, the fixed reference coverage gates, model weights and the grid spacing. Both arms use the same gates. We first computed the decisions at eight and sixteen bits and then checked them against rounded shader outputs. Earlier studies already reported the [observed margins](FrostMargin.md). The training replay uses the existing synthetic cases.

Let g be coverage, f the continuous frost fraction, and c the three neural corrections. The first two components control normal tilt and the third changes roughness. Only the final input feature 2f − 1 varies with frost. Both tanh layers have derivative at most one in absolute value. Summing absolute path contributions gives componentwise derivative bounds

    L = 2 |W₁[last row]| |W₂| |W₃|.

Clipping to [−1.5, 1.5] cannot enlarge differences. By the product rule the change in g f clip(cᵢ) per unit change of frost is bounded by g times Aᵢ = 1.5 + Lᵢ. Applying the [material equations](../materials/ice.py) gives the following constants before multiplying by g.

| Channel | Formula | Constant |
|---|---|---:|
| Roughness | 0.42 + 0.16 A₃ | 2.1190235910 |
| Normal | 0.14 √(A₁² + A₂²) | 1.8413297524 |

The normal before normalization has last coordinate one. The derivative of normalization is an orthogonal projection divided by vector length. Along the segment between any two such vectors the length is at least one, so integration gives a distance bound of one times the original distance.

Rounding to b bits perturbs f by at most 1 / [2(2ᵇ − 1)]. Multiply this by the channel constant and each gate, then sum over the four history and schedule cells of each arm. Each site has the same upper bound. The triangle inequality therefore bounds the absolute change in the higher-minus-lower RMS drift gap by this sum. Certify the ranking only if that limit lies strictly below the distance to the nearest tie boundary at ±10⁻⁹.

## Results

Strict means at least one continuous channel had a strict ranking. Active means at least one coverage gate was positive. Both are subsets of All. Field uses actual rounded outputs. Missed counts its joint successes that the global test could not establish.

| Bits | Group | Pairs | Roughness | Normal | Both | Field | Missed |
|---|---|---:|---:|---:|---:|---:|---:|
| 8 | All | 164 | 63 | 63 | 63 | 64 | 1 |
| 8 | Strict | 97 | 0 | 0 | 0 | 1 | 1 |
| 8 | Active | 101 | 0 | 0 | 0 | 1 | 1 |
| 16 | All | 164 | 73 | 63 | 63 | 140 | 77 |
| 16 | Strict | 97 | 10 | 0 | 0 | 74 | 74 |
| 16 | Active | 101 | 10 | 0 | 0 | 77 | 77 |

The [design](FrostInputBoundPlan.md) fixes the bound before examining the parameters. The [calculation](frost_input_bound.py) checks path sums with rational arithmetic and threshold decisions with high precision. The inequalities concern the real function. The numerical implementation uses floating-point fields and lacks directed rounding. No certified label disagreed with replay. Run `python -B penalties/test_frost_bounds.py` for both methods. The test offers no speed or visibility guarantee.
