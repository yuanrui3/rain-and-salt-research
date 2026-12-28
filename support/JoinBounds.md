# How many sites changed if the matches are off by one step?

In the [stamp and wash example](README.md), the same 110 sites carry film at both eight and ten seconds under both orders of events. At each time we measure how far apart the two orders are. **Roughness contrast falls at 41 sites and rises at none.** The other 69 sites stay tied.

A deliberately wrong match can turn that result into **21 increases and 20 decreases**. It moves 38 late observations to adjacent sites, each by just one horizontal or vertical grid step. Every assigned site still has the correct absolute thickness contrast. The mean change in roughness contrast on the 110 retained sites remains −0.001981.

![Correct matching gives 41 decreases. A one-step reassignment gives 21 increases and 20 decreases. Both maps have 69 ties.](join.svg)

Each symbol sits at the early coordinate. Both panels use the same two collections of scores. A triangle points up when the gap between event orders grows and down when it shrinks. Dots mark ties. The mean on the changing set rises for a separate reason described in the [membership analysis](README.md).

## What could be inferred without reliable site identifiers?

Keep the 110 sites fixed and use every late observation exactly once. For each row we minimize and maximize each count separately. Each cell gives the smallest and largest attainable counts, including both ends. Different extrema can need different assignments. A step is one spacing on this synthetic grid.

| Contrast | Allowed match | Increases | Decreases |
|---|---|---:|---:|
| Thickness | Same site | 0–0 | 0–0 |
| Thickness | One step or stay | 0–8 | 0–8 |
| Thickness | Also match thickness contrast | 0–0 | 0–0 |
| Thickness | Anywhere | 0–41 | 0–41 |
| Roughness | Same site | 0–0 | 41–41 |
| Roughness | One step or stay | 0–25 | 20–41 |
| Roughness | Also match thickness contrast | 0–21 | 20–41 |
| Roughness | Anywhere | 0–41 | 7–41 |
| Normal distance | Same site | 22–22 | 19–19 |
| Normal distance | One step or stay | 15–34 | 11–29 |
| Normal distance | Also match thickness contrast | 15–30 | 11–26 |
| Normal distance | Anywhere | 3–41 | 2–41 |

The third row of each group requires both proximity and agreement on absolute thickness contrast. It does not require matching both raw thicknesses. All scores for a site travel together. Differences up to 10⁻¹² count as ties in the corresponding units. Thickness is in millimetres. Normal distance is the length of the difference of the unit vectors.

## Why the bounds are exact

Give each permitted early-to-late pair cost one for an increase and zero otherwise. The minimum-cost assignment gives the smallest number of increases. Minimizing the complementary cost gives the largest. Repeat for decreases. Forbidden matches receive cost 111 during the search, more than the cost of any permitted assignment. We reject any returned forbidden edge.

For every result, the [solver](join_bounds.py) returns a permutation and checks integer row and column prices. Their sum on each permitted edge is at most that edge's cost. Adding over any assignment uses every price once, so the sum of the prices is a lower bound. Equality on all selected edges proves optimality. [Small tests](test_join_bounds.py) check all 512 three-by-three eligibility patterns by enumeration with three score pairs, two directions and both objectives.

## Can one assignment attain both roughness extremes?

Yes. We checked this after calculating the separate bounds. The [saved assignment](join-witness.txt) lists only moved coordinates, with every other site fixed. It has seven two-site swaps, two four-site cycles, one six-site cycle and one ten-site cycle. Replaying that same assignment gives 21 increases, 20 decreases and 69 ties for normal distance as well. The correct normal counts are 22, 19 and 69.

We also checked this particular assignment without using the solver or its prices. Give early site A the late observation currently assigned to B. For each of the 482 permitted choices, measure the gain at A in the count of increases. The [independent check](test_join_witness.py) finds a zero or one label for each site such that every gain is at most the label of B minus the label of A. Any other assignment consists of cycles of these exchanges. The label differences sum to zero around each cycle, so no assignment can produce more increases. A second labeling proves that no assignment can produce fewer decreases. The correct site pairing fails both optimality checks, as expected because it was never chosen to reverse a count.

This adversarial construction selects matches using the measured changes. It gives no estimate of registration accuracy or how often errors occur. It leaves coverage fixed and excludes missing sites, interpolation and occlusion. For independent captures, establish identity from geometry or persistent identifiers before looking at the scores. Matching by how well a measurement agrees with the model could hide a real prediction error.

## Reproduction and scope

The [single-swap audit](JoinSensitivity.md) was exploratory. Its results informed the [bounds plan](JoinBoundsPlan.md). The [joint check](JoinWitnessPlan.md) followed the separate bounds. These are diagnostics on an open synthetic fixture. No new fit or independent camera data contributed.

From the repository root run `python -B support/join_bounds.py` and `python -B support/join_witness.py`. Compare with the [bounds](join-bounds.txt) and [assignment](join-witness.txt). Run `python -B support/test_join_witness.py` to reconstruct each pair from scalar film states and the shared material evaluator without importing the assignment solver. Run `python -B support/join_plot.py` to check the figure.
