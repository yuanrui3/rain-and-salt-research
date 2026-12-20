# Four terrain probes suffice for a guaranteed mark at one site

In the [bank comparison](DatumResults.md) we checked 2²³ possible sign assignments to ask how many histories change **on one shared map**. A cheaper question is useful when deciding which individual marks to retain. Pick one history and one registered site. How small could its final moisture difference be on any admissible map?

**Four terrain settings give the exact minimum at every site.** Each setting requires one flood threshold calculation with the passage open and one with it closed. Once computed, the resulting eight fields can be reused for any number of water histories. No timing or memory benchmark is implied.

## Conditions

Use a finite connected graph with integer vertex heights, integer edge crests and integer water levels. A site is reached from the source when some path has every height and crest at or below the water level. Each uncertain height or crest has its own static offset of magnitude below one. All combinations of signs are allowed. The same offset follows the one movable crest through its two positions. A fixed floor at zero is harmless if every access threshold is positive. Every feature that can set a threshold must be uncertain.

One branch starts with the passage open. The other opens it later, lowering its crest to the same height. The water history is prescribed and shared. Both branches start dry and reset to 1 on a wet tick. Every dry tick halves moisture. The comparison is always-open minus delayed opening. It is nonnegative because the open branch is reachable whenever the delayed branch is.

## Four settings and a proof

At integer stages a nonpositive offset leaves an integer threshold unchanged and a positive offset raises it by one. Compute open and closed access levels for each combination of two signs.

| Setting | Moving crest | Every other uncertain feature |
|---|---|---|
| 1 | Low | Low |
| 2 | Low | High |
| 3 | High | Low |
| 4 | High | High |

Write p and c for the open and closed thresholds at setting 1. Opening only lowers a crest, so p ≤ c. Setting 4 gives p+1 and c+1. Between those extremes each threshold has only two possible values.

* **If p = c**, setting 1 already gives no difference. The minimum is zero. We make no upper-bound claim for this case.
* **If p < c**, condition on the moving crest’s sign. For either threshold, its two endpoints from that pair of settings give exactly its possible values by monotonicity and integrality. All combinations of these endpoints within the same crest sign are attainable at this site.

To see why the second statement holds, test open connectivity at level p. Features below p always pass and those above p always block. Only signs on features with nominal height p can change the answer. The closed test at c likewise uses only signs at c. The two sets of **unchanged** features are disjoint. The sole feature with a different nominal height in the two tests is the moving crest, whose sign we fixed. We can therefore assign both sets of signs simultaneously. Compute the moisture difference for each resulting threshold pair and keep the minimum. When p < c this also gives the maximum.

For a fixed pair, a shared wetting after the edit forces equality. Otherwise the final readings follow from each branch’s last wet tick before the edit. The routine in [robust_site.py](robust_site.py) takes the first common open tick as a zero-based index.

## Why two extreme settings can mislead

Take levels (2,1,0) and open the delayed passage before the third tick. Consider one edge from a source of height 0 to a destination of height 1. The crest falls from 2 to 0. All-low gives thresholds (1,2) and all-high gives (2,3). Both maps leave a difference of 1/4. Raising just the destination gives (2,2), eliminating the difference.

Now lower the nominal destination to 0 and let the crest fall from 2 to 1. The all-low and all-high readings stay identical to the first example. This time the two thresholds follow the same crest sign. Only (1,2) and (2,3) are possible. The minimum is 1/4. Mixing settings across the crest sign would incorrectly give zero.

There is also a failure case if the independence assumption is dropped. In the first example, constrain the destination and the moving crest to share a single offset. The mixed pair (2,2) is now impossible. Treating the two offsets as independent would understate the minimum by 1/4.

## How far the result goes

The minimizing terrain can depend on the site. Even if every site individually permits a tie, simultaneous ties need not be possible. Do not add site minima to get the fewest affected histories on a common terrain. The argument also loses its independence guarantee if several vertices share a height error or several crests move together.

## Related geometric questions

[Driemel et al.](https://doi.org/10.20382/jocg.v4i1a3) study drainage and watershed uncertainty under interval elevations. [Rav, Lowe and Agarwal](https://pure.au.dk/portal/en/publications/flood-risk-analysis-on-terrains/) estimate flooding probabilities over uncertain terrains given rainfall. [Arge et al.](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.SWAT.2020.6) support sea-rise queries with changing forecasts and terrain edits. Here the water history is given. We ask if two opening schedules leave different moisture at one point under every common assignment of the signs. We claim no priority for uncertain terrain analysis, dynamic flooding queries or the general idea of separating independent variables.

## Checks

Run `python spill/test_robust_site.py` for the two analytical examples and 729 invented triangle configurations. The test compares the possible threshold pairs with all 64 sign assignments per triangle when p < c. For the distinct threshold cases it checks 5,500 histories and opening times by forward replay. These are numerical checks of a discrete threshold model. They do not estimate channel flow, perceptibility or the cost of integrating the method in a renderer.

As a post hoc check, `python spill/check_pointwise.py` computes the guaranteed differences from the eight fields on the original bank graph. It then compares those decisions against the full sign enumeration. It reproduced all 5,760 history–site decisions, including the six guaranteed differences. This verifies the same previously observed outcomes using a separate calculation.
