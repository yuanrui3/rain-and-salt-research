# Can the pond level forget what a wet bank remembers?

## Design before scoring

A water ledger can be exactly right at the endpoint and omit the history a material needs. Test this implication with a constructed receding shoreline. The setup reuses the [bounded store](Storage.md). Its moisture signal and the connection to [our fixed synthetic material](../materials/Design.md) are invented. This is a within-model diagnostic on a training phase, with no claim that a snow response describes actual wet soil.

## Ordered events and a registered surface

Fix capacity 4, initial volume 0 and a stage equal to volume in arbitrary units. Use all distinct permutations of (+2,+2,−2,−2,0,0). Keep all histories including ties. Each update applies the bounded store, then uses the post-event stage. Set the initial moisture to zero. At each of 16 fixed heights h = (i+1/2)/4 for i = 0,…,15, reset moisture to one if stage ≥ h. Otherwise halve the prior moisture. There is no lateral transport, capillary rise, evaporation feedback to the pond or interpolation between ticks. Use exact rationals for the ledger and moisture.

Group by final volume, cumulative spill, unmet demand and maximum post-event stage. Compare every unordered pair of distinct histories within each group. Count histories, distinct groups, nonsingleton groups, within-group pairs and unique moisture profiles. The primary state question is whether any within-group pair has different final moisture. Report the maximum absolute component contrast over all such pairs with the first witness in lexicographic event order. Report the fraction of pairs with different profiles within each group and across pairs. Different pairs are not independent.

## What a skip must retain

For a fixed input history store only post-event water levels that strictly exceed every later level, together with their tick. Discard levels below all sites. A later event reaching at least the same height overwrites all earlier exposures up to that height. At each height, the last surviving event that reaches it specifies the remaining number of dry ticks. For each history compare this summary with direct wetting and drying and with all 32 ways to split at the five internal boundaries. Carry actual pond volume across blocks and use absolute event times. Preserve all event times when splitting. Report the largest number of retained entries and the maximum absolute error. Stop if any split changes a single site. Check monotonicity across height, final submerged sites, all-dry and all-submerged controls, an exact height tie, and a construction in which equal maxima occur twice.

## Does the difference reach the material?

Use the phase 0, mask 1, continuous scalar interface of the archived analytic and learned ice materials without refitting. Assign the heights in order to the 16 surface coordinates of the [earlier comparison](../trampling/ReadoutPlan.md), lexicographic (u,v) order. Only the input signal changes. This probes whether a lost history can propagate through two known nonlinear functions. The numerical signal is used as the frost input solely for this sensitivity test.

For each material and pair calculate RMS of roughness differences across sites and RMS of Euclidean differences of the three normal components across sites. Report counts above 10⁻¹², maxima and first maximizing pairs, using lexicographic order for ties within 10⁻¹². For each material and channel report half the maximum pair distance as a lower bound on the worst-case error of any predictor that uses only the group key. This need not be tight over larger groups or for unit-vector predictions. Check against an independent scalar implementation and a constant-output negative control. No light model or perception threshold. Publish this design before calculating any outcomes. Stop interpretation on any failed identity or discrepancy between implementations above 10⁻¹².
