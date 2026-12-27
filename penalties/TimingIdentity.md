# The robust example was the same storm in all four comparisons

One synthetic storm pair kept all six changes for every weighting of early and late errors under both materials and both coverage choices. A different pair needed a mixture in each of the four comparisons. Neither endpoint worked for that pair. The [uncorrected solver](SolverTiming.md) beat both fitted corrections on thickness drift and error in the first pair. These identities were unresolved by the [previous counts](TimingMix.md), which reported one example of each kind in every configuration.

The six changes compare two training weights. The higher weight reduced the thickness contrast’s sensitivity to update timing and its error against a fixed reference. It increased both quantities for roughness and for shading normals. The comparison always uses both update schedules to measure sensitivity. Only the averaging of the two errors varies.

## What had to be checked?

For each of 164 storm pairs, cross neural and analytic prediction materials with reference and predicted ice coverage. A single early weight applies to the three errors in a configuration. Interior only means some weight works but neither endpoint does.

| Membership test | Storm pairs |
|---|---:|
| Every weight in all four configurations | 1 |
| Interior only in all four | 1 |
| Interior only in at least one | 1 |
| One weight works in all four | 5 |
| Each configuration admits a weight of its own | 5 |
| At least one configuration admits some weight | 6 |

The last three counts concern existence. Requiring one common weight could in principle remove storms. For instance, one configuration might need more than half the weight on the early schedule and another less than half. Here the [same five pairs](Membership.md) already passed in all four configurations at equal weights. The reference coverage comparisons each admitted only five pairs even when weights could vary. Those two facts force both counts of five.

The new information comes from matching storm identities at the endpoints and outside that common set. In particular, the two predicted coverage comparisons each admitted six pairs for some weight. Their union also contained six, so the extra pair was the same under both materials.

## Checks and limits

The [design](TimingIdentityPlan.md) uses the original synthetic training cases. The [reader](timing_identity.py) checks the order and uniqueness of the starting states and forcing, then combines the twelve signed error requirements per pair. It intersects strict linear inequalities and tests the breakpoints and intervening intervals independently. A separate 60-digit calculation on the same simulation inputs maximized the smallest signed advantage over the endpoints and pairwise line intersections. All 984 membership decisions agreed. The [decimal calculation](timing_decimal.py) and both rational checks share the same floating-point model outputs. The extra digits check the scoring arithmetic only.

Run `python -B penalties/test_timing_identity.py` for the [controls](test_timing_identity.py) and table. The six decisions per pair are related. They provide no additional independent storms. None measures how often players notice a visual difference.
