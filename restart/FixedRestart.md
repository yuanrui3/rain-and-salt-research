# When the average gets worse as every original site improves

A disappearing footprint changes which locations remain available for comparison. We used a synthetic stamp to ask whether an increase in reported error means the material became less accurate at the same locations. The answer depends on which locations the reader follows.

In the [restart example](README.md), one branch deliberately deletes the stamp's contribution when its record expires. The error at a site is therefore the magnitude of the response that the ordinary stamped branch still has relative to omission. We measure absolute differences in thickness and roughness and Euclidean distance between the two unit normals. A site qualifies for the moving group when exactly one of the two ordinary branches has film. Neither the faulty prediction nor record availability selects sites.

| Mean discrepancy | 10 s, original 54 | 12 s, original 54 | 12 s, current 56 |
|---|---:|---:|---:|
| Thickness in mm | 0.240741 | 0.115741 | 0.281250 |
| Roughness | 0.095793 | 0.045279 | 0.116402 |
| Normal distance | 0.013821 | 0.006396 | 0.016235 |

Every original site improves in all three measures. Comparing the two time-specific groups gives the opposite direction for every mean. The original 54 include 17 sites where the film clears and the error reaches zero. Even among the 37 that remain eligible, mean normal distance falls from 0.016439 to 0.009335. The other 19 sites in the later group began with film in both branches. They enter when one branch dries. Their mean normal distance at 12 seconds is 0.029672, over three times the continuing group's mean.

The improvement does not extend to every site in the union. At each of the 19 entrants, the thickness difference stays at 0.5 mm. Roughness error falls at all 19. Normal error rises at 11 and falls at eight. Mean normal error among entrants rises by 0.000353, even though the average over all 73 locations falls from 0.017854 to 0.012454. Fixed thickness contrast does not fix the normal response when the underlying amounts change.

Both summaries have a use. The moving group answers how large the error is where the branches currently disagree on film presence. The fixed group follows the sites originally affected by that particular disagreement. To interpret changes, give both means and state how many sites enter and leave. Separate the sites that remain eligible if recovery to zero could dominate the result.

This is one retrospective example with a prescribed deposit, a deliberately faulty storage policy and a fixed synthetic material. Each measurement concerns a change in response. None estimates real material accuracy, visibility, collision quality or the frequency of such reversals.

Why did normal error increase at eleven of the nineteen new sites? The [analytic comparison](Entrant.md) finds the same eleven increases without a network and separates the effect of normalizing a vector from changes in its slope.

## Reproduction

From the repository root, run `python -B restart/fixed_restart.py` and `python -B restart/check_fixed_restart.py` with NumPy and assertions enabled. We inspected the time-specific averages and derived the fixed thickness and roughness directions before resolving the normal direction at individual sites. The scalar and vector checks share the calibration weights and phase generator. They compare the registered locations in different traversal orders, check thickness exactly and allow absolute differences of 1e−12 for material errors. The moving means must agree with the rounded [original report](results.txt) within 5.01e−10.
