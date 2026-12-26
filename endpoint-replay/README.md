# Can two endpoint replays replace a table of representative heats?

A saved interval of initial heat can carry more information than its midpoint. Suppose the renderer can run the forecast twice, once at each endpoint of the saved interval. At every site and observation, average the two roughness values and normalize the sum of the two shading normals. Can this attain the smallest possible peak shading error for a given encoder grid?

This is a display experiment. The output need not describe any single pond history. It cannot by itself answer which state a player action should affect. The cost includes a second replay. The distinction is useful when separating error due to the save from error due to requiring a physically consistent decoded state.

## A sufficient condition

A coordinate here means one forecast and one timestamp. A cut is a heat where at least one coordinate changes its canonical material symbol. Assume none of the cuts coincides with a point of the encoder grid. Within each saved interval require that **each coordinate changes at most once**. Different coordinates can still change at many different heats in the same record.

Every coordinate then has at most two targets, represented exactly by the traces at the two endpoints. The earlier endpoint represents the right limit even if the endpoint belongs to the preceding record. This is where the absence of grid coincidences matters.

For roughness values a and b, the midpoint has worst absolute error |a−b|/2. No single value can do better. For unit normals u and v, the normalized sum maximizes the smaller dot product with the two targets. For any unit prediction w,

    min(w·u, w·v) ≤ w·(u+v)/2 ≤ ‖u+v‖/2.

The normalized sum attains equality unless the targets are antipodal. At antipodes any perpendicular unit vector suffices. For chord length d between u and v the minimum worst chord is

    d / sqrt(2 + 2 sqrt(1 − d²/4)).

The denominator avoids subtracting nearly equal numbers for nearby normals. Because each transition falls strictly inside a grid cell, every encoder using these boundaries must assign both sides the same record. The largest two-target radius is therefore a lower bound even with arbitrarily many records. If the sufficient condition holds, endpoint replay attains this bound across every coordinate and registered site simultaneously.

## How many boundaries suffice?

Take two consecutive changes x and y of a single coordinate. They must be separated by at least one boundary. With grid denominator M the eligible integer positions run from floor(Mx)+1 through floor(My). If this list is empty the sufficient condition is impossible. This need not make the shading optimum unattainable by a different construction.

Collect all such integer intervals across all forecasts and timestamps. In increasing order of right endpoint, whenever an interval contains no selected point, select its right endpoint. This gives a feasible boundary set. The intervals forcing selections are pairwise disjoint, so every solution needs at least as many points. The number of records is one more than the number of boundaries. This minimizes records for the sufficient condition alone.

The first and last endpoints are implicit. Storing only the internal boundaries avoids a separate reconstruction column. No future forecast is required to select the record.

## Why the displayed surface can lose the history

Consider a single indivisible grid cell, with two observations of one roughness value. The entries below are invented. As heat increases the first observation switches once, then the second switches once.

| Possible initial heat in the cell | First observation | Second observation |
| --- | --- | --- |
| Low | 0.8 | 0.8 |
| Middle | 0.2 | 0.8 |
| High | 0.2 | 0.2 |
| Display from both endpoints | 0.5 | 0.5 |

Every single-history choice among these three rows incurs peak error 0.6 for some target. Combining the two endpoint histories cuts that error to 0.3. No heat in this cell gives the displayed pair. If a later action depends on which observation switched, the displayed pair cannot tell us what to do.

## When a second change matters

For one observation, consider three successive roughness values inside the cell.

| Trace | Endpoint prediction | Worst error | Best possible scalar error |
| --- | --- | --- | --- |
| 0.8, 0.5, 0.2 | 0.5 | 0.3 | 0.3 |
| 0.8, 0.1, 0.2 | 0.5 | 0.4 | 0.35 |

In the first row a second change is harmless. In the second it visits a value outside the endpoint range. The best prediction becomes 0.45, halfway between 0.1 and 0.8. Failure of the no-repeat check alone cannot distinguish these cases.

For normals, even testing that every pair is close enough can miss a constraint. Take three mutually perpendicular coordinate directions in one cell. Each pair has a midpoint with worst chord √(2−√2). The three together need √(2−2/√3). At least one component of a unit prediction is at most 1/√3, and the normalized sum of all three directions achieves equality. This is another reason to distinguish a two-target certificate from a test of general display feasibility.

## What the smaller peak costs

| Decoder | Records | Shared bytes | Peak normal chord | Peak roughness error |
| --- | ---: | ---: | ---: | ---: |
| One heat | 30,723 | 245,780 | 0.000524433487 | 0.002150927563 |
| Two endpoint replays | 2,218 | 8,868 | 0.000262216746 | 0.001075463782 |

In the [results](Results.md), the common table has 2,218 records. Only the 2,217 interior boundaries need storage. A scan from the opposite end of the grid gave the same count. As an additional check, we packed all boundary histories directly from the three weather laws and recovered the same sets of differing observations as the transition lists. The no-repeat condition limits the changes **at each timestamp** as heat varies. Many different timestamps can change within the same record.

At −3 °C one record had 88 such timestamps. This forecast also has an independent [separation check](../normal-geometry/EffectiveTraceResults.md) for all 38,781 pairs of distinct canonical fields. In each evaluator the smallest maximum site distance exceeded 1.69 × 10⁻⁶, taking the larger of the normal chord and absolute roughness difference. At each changed time the midpoint is at least half that distance from either field, up to normalization error. For the spherical midpoint the two distances are equal, so the triangle inequality gives the same conclusion as for the scalar average. The true target is one of the two fields. Thus the blend differs numerically from the target at all 88 times for every heat assigned to that record.

This last inference is retrospective. It is specific to the −3 °C field check and does not measure perceived flicker or frequency under a distribution of saves. The smaller peak also says nothing about a player who returns between observations. The [continuous-clock plan](../free-clock/Plan.md) addresses that gap. A [separate storage plan](../ordered-save/Plan.md) keeps the original single-heat table and changes its binary layout.
