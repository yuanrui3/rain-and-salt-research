# Whole-interval test of a single liquid heat save

Freeze before scoring. This retrospective test reuses the known cooling experiment and published boundaries. The purpose is to compare a forecast-independent encoding with the forecast-specific [mismatch bound](../normal-geometry/RadiusPlan.md). No held-out histories are used. The primary endpoint is the worst number of changed **grouped timestamps** across initial heats H in [0,1]. Determine whether the fixed encoder meets the optimal radius if the previous study certified it. If a gap remains, compare against both bounds and allow an unresolved verdict.

## Record and observation law

Save once using i = min(45246, floor(45247 H)). Reload (i+1/2)/45247 and evolve without further commits. The encoding uses no weather information. Evaluate under the same two hours of cold forcing as the [trace study](../normal-geometry/TraceCapacityPlan.md). Both reference and replay sample the continuous solution at 0, 10, …, 7200 seconds. With a = 5243/8500, b = 41652/104650, the time to zero heat is T(H) = 3600 log(1+bH/a)/b seconds. Thereafter age u in seconds gives ice thickness x = au/3600 and rime r = 0.8(1−exp(−0.23u/3600)). Before onset set both to zero. Round half upward after multiplying coverage smoothstep(x/1.25) or frost 0.85r smoothstep(x/1.6) by 255. Smoothstep uses 3z²−2z³ on z clipped to [0,1].

## Exact partition and independent replay

Partition heat by the union of the 95,332 verified raw cuts mapped through F(t) = a(exp(bt/3600)−1)/b, every interior bin edge and both endpoints. Check that no cut coincides with an edge, endpoint or bin midpoint. Use rational enclosures for comparisons. For z in [0,1], bound exp(z) by its positive Taylor partial sum and the first omitted term divided by 1−1/(n+2) for degree n. If ambiguous refine cut widths to 10⁻²⁵ seconds and degree to 48, then stop on unresolved order. A byte cut belongs to its left interval and an interior heat edge belongs to its right interval. With no coincidences every boundary outcome occurs in an adjacent open interval. Discrete maxima therefore include endpoints.

For each interval compare the reference and replay at all timestamps. Count a simultaneous change of two components only once. Report separate histograms of raw and grouped mismatch counts by total heat length, including zero. Also report maximum count and first witnessing interval in increasing heat order, the mean count under uniform heat, and fraction of heat with any change. Use 12 decimal places for heat lengths and witness endpoints. Require the total uncertainty from interval widths below 10⁻¹⁰ for each reported length. Uniform heat is a geometric measure, not a frequency estimate.

Use one path based on ordered boundary events. Cross-check every interval by directly packing its interior representative and decoded midpoint in binary64, independently classifying support and zero frost. Require exact mismatch counts and changed timestamp sets per interval. In ambiguous binary64 cases use a second higher precision calculation or report unresolved. Check histogram lengths and means independently to 10⁻⁹. Require grouped counts never exceed raw counts. Preserve all failures.

## Magnitude check

For each interval, consider every changed grouped timestamp. Report the largest normal chord at any site and largest absolute roughness difference at any site across the entire partition, with the first interval, time and site attaining each maximum in the first evaluator. Use the unchanged two material evaluators on all reached pairs. Check finite fields, unit normals, agreement of components and maxima to 10⁻¹². Require equal symbols to map to identical outputs within that tolerance. Report maxima to twelve decimal places. Do not infer visibility or performance at other cooling rates.

Run `python heat-replay/test_partition.py` for invented ties, mismatches, interval weights and exponential enclosure checks.
