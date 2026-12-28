# Four matched lights can conceal a roughness change

On a flat site, roughness 0.2 at unit gain and roughness 0.8 at gain 0.4407037410 give the same four readings to the displayed precision. A vertical fifth lamp separates them by 0.4474370072 in linear brightness. The ambiguity is exact before rounding the gain.

We used the [four synthetic lights](../acquisition/study.py) at a single instant and deliberately allowed one unknown positive gain common to all lamps. The original timing comparison fixed that gain. This question differs from [directional coverage](Directional.md) for a diffuse scaled normal. Here the four rows span three dimensions but the response is nonlinear and includes roughness.

## The ambiguity also occurs on a tilted surface

Write the unit normal as (x,y,z) with z positive and the camera directly overhead. For a in {x,−x,y,−y} each lamp gives gain times

    F(a,z,r) = (0.6a + 0.8z) [0.3 + 0.5 ((a + 3z)/√10)^(2/r² − 2)].

At x = y = 0 every row gives the same number. Any change in roughness r can be absorbed by rescaling the gain. The vertical lamp instead gives 0.8 times gain on a flat surface, independent of r. The ring response there increases strictly with r in the tested range. For a known flat normal, the fifth observation therefore separates gain and roughness.

Now set x = y = a with |a| ≤ 0.1/√2. Only two distinct signals remain. Their ratio is F(a,z,r)/F(−a,z,r), with z = √(1 − 2a²). Its derivative with respect to a is strictly positive. In fact |dz/da| < 1/3, so the incident and half-vector cosines increase strictly in the numerator and decrease strictly in the denominator. The exponent is positive here and every cosine stays positive.

Consequently, near each tested diagonal tilt, a small change of r admits a nearby tilt preserving this ratio by the implicit function theorem. Rescaling the common gain then restores both signals exactly. This is a local family of identical observations, stronger than finding a small singular value. The construction allows tilt to change.

## How much roughness signal survives the fit?

Take the derivative of the brightness vector with respect to roughness at gain one. Remove its least squares projection onto the x and y derivatives and, when gain is unknown, the log-gain derivative. The norm left over measures the smallest first-order signal per unit roughness change after adjusting those other parameters. It is a Euclidean norm over lamps, without dividing by their count.

| r = 0.4, tilt length | Known gain, four | Unknown gain, four | Unknown gain, five |
|---|---:|---:|---:|
| Flat | 1.515 | 0 | 0.982 |
| Axial 0.1 | 1.400 | 0.04856 | 0.866 |
| Axial 0.01 | 1.514 | 0.0005246 | 0.980 |
| Axial 0.001 | 1.515 | 0.000005250 | 0.982 |
| Diagonal 0.1 | 1.402 | 0 | 0.859 |

At each of the three tested roughness values the axial four-light residual with unknown gain fell by about a factor of 100 from length 0.01 to 0.001. All nonzero axial and oblique cases exceeded the numerical threshold. All flat and diagonal cases fell below it. With the fifth lamp the minimum residual on this grid was above 0.16. Adding that lamp also adds a measurement. The example does not establish an optimal five-lamp design or global uniqueness.

[Plan](RingGainPlan.md) · [Results](ring-gain.txt) · [Reproduction](ring_gain.py). The calculation verifies all four base signals against the original shading function, checks analytic derivatives against 65-digit centered differences and compares the residuals against an independent high-precision solve. It uses one invented response with positive cosines. No calibrated image, neural fit, timing drift or performance on a measured surface enters these numbers.

[The local expansion](RingSlope.md) explains the quadratic loss and the role of azimuth.

[Finite matches](RingPair.md) test a roughness change of 0.6 at three nonzero tilts.
