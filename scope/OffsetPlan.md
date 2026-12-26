# Does alignment of rounding thresholds suppress a shared error?

The [roughness comparison](MaterialBoundResults.md) found large proportional factors even for the linear control. Here we ask a different question. When the two histories have the same input error within each schedule, how much does the *relative location of rounding thresholds* matter at fixed decoded starting values?

## Design before evaluating fitted tables

Reuse the [same calibration tables](MaterialBoundPlan.md), including all 16 sites, phase 100, full coverage, three decoders and six ordered low-to-high pairs. Use [the existing decode function](material_bound.py), including the independent output check. The exact decimal anchors round half up to codes 38, 115, 179 and 242. Replace their continuous positions as specified below. This is a constructed sensitivity analysis on previously studied tables, with no new weather histories or fitted parameters.

For a pair of codes i < j use byte coordinates (divide by 255 for normalized input). Fix the first history at i. Place the second history at j, j − 1/4 and j + 1/4 in turn. Give each schedule an independent offset in the closed interval [−1,1] byte units, common to the two histories. All three placements have identical starting codes and each history can reach the same three codes. Thus the [independent bound](Radius.md) B must be identical across placements.

Let A be the shared bound for aligned centers and L and H the shared bounds for the negative and positive displacement. Let M = (L + H)/2. At aligned centers, the simultaneous transitions omit the intermediate pairs of codes possible when staggered. The three aligned pairs remain reachable for either displacement. Hence A ≤ min(L,H) and max(L,H) ≤ B. These weak inequalities follow from the construction. The size of any reduction remains empirical.

## Decision and checks

For each method, count M = 0 separately. Of cases with M > 0, count 2A ≤ M by exact arithmetic and report minimum, median and maximum A/M (average middle two for even counts). Report each code pair and pooled results. The primary claim requires a strict majority of eligible neural cases to pass. An empty denominator is unresolved. Report analytic and base controls separately. A perfectly affine table gives A = 0 and L = H = one absolute code increment, so success alone cannot establish a neural effect. Preserve failures. These shared sites are descriptive and give no estimate of the frequency of correlated errors or visible changes in play.

Use the [offset calculation](radius_bound.py) with binary64 table entries converted to exact fractions. Independently enumerate the three simultaneous pairs (i+k,j+k) for k = −1,0,1. For L add (i+k+1,j+k) for k = −1,0. For H instead add (i+k,j+k+1) for k = −1,0. Check the range of decoded differences on each set against the event calculation. Verify B directly from the extrema over both three-code neighborhoods. Stop on disagreement. Require equality of printed counts and six-place summaries on reproduction.
