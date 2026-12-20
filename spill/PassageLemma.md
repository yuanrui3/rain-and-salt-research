# When a later crest erases an earlier one

Fix a site and a finite sequence of nonnegative water levels. At each tick the site has a prescribed positive threshold. It is wet exactly when the level meets or exceeds that tick's threshold. The threshold sequence here is fixed independently of the water history.

Keep each level that strictly exceeds every later level and store its time. Test each retained level against the threshold **at its original time**. This recovers the last wetting for **every** unrestricted sequence of nonnegative real levels if and only if the thresholds never increase.

* Sufficiency. If the last wetting were discarded, a later level would equal or exceed it. The later threshold could only be lower or equal. This gives a later wetting, a contradiction. Retaining a subset of actual events cannot invent a wetting.
* Necessity. Take any two ticks i < j with a strictly higher threshold at j. At both ticks set the level equal to the threshold at i. Set all other levels to zero. Only tick i wets the site. The equal later level discards it.

The necessity argument does not guarantee an admissible counterexample when a particular storage law restricts levels. For a fixed graph source, lowering edge crests can only expand the set of paths below any given level. Every path previously usable is still usable, so no site's minimum required level can rise. This proves the sufficient condition for opening a passage.

Even for an opening, the timestamps carry information. Applying the final thresholds to earlier records can invent wettings. Conversely, if a threshold rises, retaining separate records per constant interval is always sufficient. The global last wetting is the latest of the interval-specific last wettings. A timestamp alone determines final moisture under the reset-and-halve rule. The argument does not cover partial wetting or geometry whose evolution depends on unrecorded water or soil states.

## A clock for weather-dependent drying

Suppose dry ticks multiply moisture by a factor in (0,1] that can vary with the weather. All sites share the same factor at a given tick. A wet tick still overwrites moisture with 1. Maintain D(t), the sum through tick t of minus the logarithm of each factor, including wet ticks. For a site last wetted at tick j, final moisture is exp(D(j) − D(T)), by cancellation of the terms through j. A never-wet site starting dry stays at zero. This requires saving D at the retained wetting records and at the end. The timestep number by itself is insufficient if the factors are unknown.

A modest generalization permits different sites to dry at different rates. If the negative log factor at site x and tick t is the dot product of a fixed vector a(x) and a common weather vector b(t), store prefix sums of b instead of a scalar clock. The exponent is the dot product of a(x) with the difference of the two prefix vectors. This is exact for that factorization and assumes nonnegative rates. Zero factors need separate handling. An additive rain term or a partial reset can leave dependence on earlier history.

## Finite checks

Run `python spill/test_lemma.py` from the repository root. For lengths 1 to 4 with thresholds in {1,2,3} and levels in {0,1,2,3}, every one of the 120 threshold schedules satisfied the equivalence across 22,620 comparisons. The argument above covers arbitrary finite lengths.

Run `python spill/test_clock.py` for a separate check using base 2 for both the logarithm and the exponential. The two-component prefix formula matched direct rational multiplication in 20,480 cases spanning four ticks, four possible weather vectors per tick, arbitrary sequences of resets and five choices of site coefficients. In a two-tick control, move the same drying pulse from before the first tick's reset to the tick after it. Both the final weather sum and the last reset time are unchanged. Final moisture changes from 1 to 1/4. This illustrates why the weather sum at the reset matters. The [passage design](GatePlan.md) keeps its original constant drying factor.

## Relationship to existing work

[Arge et al. (SWAT 2020)](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SWAT.2020.6) study flood-height queries after forecasts and local terrain edits. Their uniform-rise discussion already describes a threshold per cell. We include equality at the threshold and impose edge crests on a graph. Our question is which past source levels must survive to answer a later question about a dry site.

[Barnes et al. (2021)](https://esurf.copernicus.org/articles/9/105/2021/) route runoff across connected depressions as water accumulates and spills. A prescribed water level with instantaneous reachability omits this redistribution. It is suitable here only to isolate the role of the edit time.

[Lu et al. (2005)](https://doi.org/10.2312/NPH/NPH05/007-016) measured drying appearance on stone and related drying curves to geometry and wetted shape. Our reset and decay rule does not reproduce those measurements. The test asks whether a fixed rule survives a time skip exactly. We claim no priority for terrain thresholds, dynamic flood queries or spatial drying models.
