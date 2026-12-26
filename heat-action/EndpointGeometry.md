# How much can two endpoint errors tell us about an action?

At one registered site and time, let u and v be the target unit normals without and with an action. Let x and y be predictions for the same two states. Suppose the two preserved scores are a = ‖x−u‖ and b = ‖y−v‖. The error in the predicted change is

    D = ‖(y−x) − (v−u)‖.

All vectors share a fixed frame. The changes are vector differences, with no renormalization. The question concerns Euclidean error in the normal response. It says nothing by itself about irradiance or what a viewer would see.

## The same two scores can hide opposite outcomes

Take u = (3/5, 0, 4/5) and v = (−3/5, 0, 4/5). Construct two decoders with the following errors.

| Decoder | x−u | y−v | a | b | D |
| --- | --- | --- | --- | --- | --- |
| Common error | (0, √15/10, −1/10) | (0, √15/10, −1/10) | 0.4 | 0.4 | 0 |
| Opposed errors | (−2/15, 4√2/15, 0) | (2/15, −4√2/15, 0) | 0.4 | 0.4 | 0.8 |

All four predictions are unit vectors in the upper hemisphere. In the first row both normals are wrong, yet their difference is exact. In the second the errors reinforce. For scalar roughness, targets 0.4 and 0.6 with predictions 0.5 and 0.7 give zero contrast error. Keep the first prediction and change the second to 0.5. Both absolute endpoint errors remain 0.1, but the contrast error becomes 0.2.

These are constructed examples. The [earlier texture comparison](../texture/InteractionResults.md) uses four endpoints and its primary reversal criterion failed. That result remains unchanged.

## A sharp interval for unit normals

Assume x and y can be chosen independently anywhere on the unit sphere subject to the two scores. If either score is zero, D equals the other score. Otherwise let θ be the angle between u and v, and set

    α = acos(a/2),    β = acos(b/2).

The unit error direction e = (x−u)/a makes angle α with −u, because expanding ‖u + a e‖² = 1 gives e·(−u) = a/2. The other error direction f makes angle β with −v. These are circles of directions, possibly points.

Rotate e around −u. Its angle γ to −v sweeps the entire interval

    I = [|θ−α|, min(θ+α, 2π−θ−α)].

To see this, the cosine of γ equals cos θ cos α + sin θ sin α cos ψ for azimuth ψ. At fixed γ, the closest f lies at angle |γ−β| from e. For the farthest f, apply the same argument to −f, which has angle π−β from −v. Writing dist(t,I) for ordinary distance to an interval gives the exact extremes for the angle φ between the errors.

    φ_min = dist(β,I)
    φ_max = π − dist(π−β,I)
    D(φ) = √((a−b)² + 4ab sin²(φ/2)).

The last function is nondecreasing on [0,π]. Each endpoint is attainable. Every intermediate value is attainable too, because the product of the two circles is connected and D is continuous. For equal nonzero scores a = b, parallel targets give a maximum of 2a√(1−a²/4), while antipodal targets force a minimum of a². The ordinary triangle bounds alone would give 2a and 0 respectively.

## What to keep in a replay log

With predictions available, store D directly or retain the cross term (x−u)·(y−v). It gives D² = a²+b²−2(x−u)·(y−v). For a mean squared score the mean cross term suffices if the endpoint means of squares use the same observations and weights. If only endpoint distances and target angles survive, the bounds above can be squared and averaged per observation before taking the root. Substituting a pooled RMS into a single-site formula has no such guarantee.

Additional constraints can shrink the interval. If both runs reach exactly the same input to the same deterministic decoder, x must equal y. A shared alphabet can also couple predictions across sites. The independent-sphere bounds remain necessary, with no general claim of simultaneous attainability under those constraints. The [incidence test](Incidence.md) addresses a different question about all common lookups.

## Numerical checks

The [implementation](chord_interval.py) evaluates equivalent sums and differences of complementary angles. For example, directly subtracting two rounded right angles can return zero for a required minimum of 10⁻³⁴ at opposed targets and endpoint scores 10⁻¹⁷. The [tests](test_chord_interval.py) reconstruct the extremizing predictions independently in Cartesian coordinates and check both unit lengths and both endpoint distances. They also cover small angles and the two rows above. These are floating-point checks, not rigorous rounding enclosures.
