# Smooth forecasts from uncertain arrival frost

**The triangle bound never exceeded the best disjoint pairing on the 512 nights.** The [primary calculation](RobustPlan.md) used a slope limit of one and a reading radius of 1/512. The mean excess after averaging over the four cases was 0.

Each synthetic night supplies two weather orders at each of two integration steps. The target is the frost response to 180 seconds of idling with automatic defrost relative to parking. The decoder may use the arrival frost reading and knows which night it is. It must respond smoothly and cannot see either the order or the step unless we supply a flag.

## Best possible mean error under the specified restrictions

Each case incurs its largest absolute error over allowed readings. The joint column averages the best achievable error over the four cases and then over nights. Positive counts nights with nonzero joint loss. Step and Order give the optima with the indicated flag. Diagonal reveals whether the binary order and step indicators differ. Revealing both gives zero. These optima use the targets to design a separate decoder for each night.

| Radius | Slope | Joint | Positive | Step | Order | Diagonal | Triangle wins | Mean excess |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0.32997906 | 512 | 0.32997906 | 0.0079165765 | 0.3299764 | 0 | 0 |
| 0 | 1 | 0.26761161 | 503 | 0.26640418 | 0.0078060189 | 0.26639983 | 0 | 0 |
| 0 | 8 | 0.17766146 | 489 | 0.17528962 | 0.0077867858 | 0.17528697 | 0 | 0 |
| 0 | 64 | 0.070920807 | 474 | 0.067801078 | 0.0076363168 | 0.067807799 | 0 | 0 |
| 1/512 | 0 | 0.32997906 | 512 | 0.32997906 | 0.0079165765 | 0.3299764 | 0 | 0 |
| 1/512 | 1 | 0.26887497 | 512 | 0.26766426 | 0.007867206 | 0.26765991 | 0 | 0 |
| 1/512 | 8 | 0.1845992 | 512 | 0.18220381 | 0.0078564639 | 0.18220116 | 0 | 0 |
| 1/512 | 64 | 0.09906429 | 512 | 0.095939931 | 0.0078549264 | 0.095940657 | 1 | 5.8024339e-10 |

Each disjoint pairing is a lower bound on joint loss. The excess subtracts the best pairing **within each night**. Subtracting the largest of the three displayed column means can give a different answer.

## Verification and scope

The [solver](robust.py) constructs four feasible error allowances. The independent [check](robust_report.py) reads the two exports directly and enumerates six edge multiplicities with at most two incidences at each vertex. Every such sum divided by eight bounds the four-case mean from below. The independent maxima and counts must match the [exact fractions](robust.txt).

Both resolutions reuse the same training histories. The radius and slope are design assumptions. No inference about performance on unseen weather, the quality of a fitted material or actual sensor accuracy follows from these bounds.
