# When does a high lamp stand in for a whole sky?

The [fixed-direction result](FixedResults.md) extends to a spatially uniform distribution of distant lights **within the same 45° cap**. It need not survive a change in which directions illuminate different points. This distinction matters under a canopy.

## A shared distribution

Let m be the sum or integral of unit lamp directions weighted by nonnegative incident intensity. Assume positive finite total intensity. Use the same distribution at every registered point, on every storm and in every history and schedule. Keep the unit diffuse response and the earlier front-facing condition.

The horizontal length of m is at most the sum of the horizontal lengths of its contributions. Each is at most its vertical component. Thus m points into the same cap and its vertical component is strictly positive. No individual response is clamped, so the integrated response at a normal n equals n·m.

With d denoting a four-cell normal contrast, the squared drift is (d·m)². Hence the difference of the two averages is exactly the gap for the single direction m/‖m‖ multiplied by ‖m‖². The three uniform rankings in the [original experiment](FixedResults.md) therefore persist for every such shared distribution. The fourth comparison remains mixed because a single light is allowed. For unit total intensity the factor lies between 1/2 and 1. A dark sky gives a tie.

This integrates illumination **before** squaring. Averaging scores of individually tested lights instead omits cross terms between directions.

## Equal intensity at each site is insufficient

Use four invented sites. Write X± = (±3/5,0,4/5), Y± = (0,±3/5,4/5), U± = (±5/13,0,12/13) and Z = (0,0,1). In each cell below list four unit normals with contrast signs + − − +. A dash means four copies of Z. All are front-facing throughout the cap.

| Site | Predictor A | Predictor B |
|---|---|---|
| 1 | U+ U− Z Z | — |
| 2 | — | X+ X− Z Z |
| 3 | — | Y+ Y− Z Z |
| 4 | — | X+ Z Z X− |

For a common unit direction (x,y,z), the **sum** of B's squared drifts minus A's is

    (36/25 − 100/169)x² + (36/25)y² + (4/25)z².

Every coefficient is positive. B has more drift under any shared sky in the cap.

Now give sites 1, 3 and 4 the direction (1,0,1)/√2 and site 2 the direction (0,1,1)/√2. Every point receives one unit of incident intensity at the same elevation, unchanged between branches and predictors. Even the irradiance of a flat horizontal reference patch is identical at all four sites. The sum becomes 2/25 − 50/169 = −912/4225. The ranking reverses when only the local azimuth varies.

The [exact check](test_sky.py) reconstructs the matrices from the four normals at each site and checks the sums. This is a counterexample to generalizing the shared-light test. No shadow map, atmospheric scattering, specular effects or change of rank on the fitted data was measured here.
