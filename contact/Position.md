# Can a second depth reading help if the probe position is uncertain?

The [common drying example](CommonResults.md) has an exact ambiguity. Even with both masks, both final totals and the signed thickness map, moving the same total loss across the surface changes the stamp's roughness response. One exact wet depth at a known upper site resolves it. Here we ask what an instrument that averages nearby depths can recover when its position and precision are limited.

## Fixed inputs and question

Reuse the 221 sites, both eight-second films and the complete continuous path in [the existing construction](SharedDepth.md). For t in [0, 1] the loss by 12 seconds is 8t on the upper left and 9(1 − t) on the upper right in units of 1/256 mm. There is no loss below y = 0. The left includes x = 0. No upper site dries completely.

All probes read the stamped branch. Average uniformly over the nine sites in a 3 by 3 square centred at (c + s, 3), with nominal integer c from −6 to 6 inclusive and unknown s in {−1, 0, 1}. Each raw reading has an arbitrary additive error in [−e, e], with e in {0, 1/4, 1, 4} in the same units. These are sensitivity settings, with no empirical calibration. Error signs can differ between readings. There is no distribution over positions or errors.

For each setting compare five reports. In each row the observer knows the initial stamped map and the probe model.

| Report | Values retained | Position |
|---|---|---|
| Located | Final depth | s = 0 |
| Final | Final depth | Unknown |
| Change | Initial minus final | Same unknown shift both times |
| Levels | Initial and final separately | Same unknown shift both times |
| Moved | Initial minus final | Shifts can differ |

The initial reading is at eight seconds and the final reading at twelve. A difference alone has error in [−2e, 2e]. Retaining two levels means two separate constraints with tolerance e each. The shifted patch is a latent part of each possible measurement. Two alternative explanations of the same report can have different shifts. Never swap shifts within one explanation when the position is fixed across time.

## Exact decision

For each nominal centre, error and report compute D, the greatest |t − u| for which histories t and u can produce **the same reported values**. For each ordered pair of allowed positions or position sequences, write each noiseless component as a + bt. The condition is

    |(a + bt) − (a′ + b′u)| ≤ 2r

for every component, with r = e for a level and r = 2e for a difference. Overlap of the closed intervals is necessary and sufficient. The conditions cut a polygon out of the unit square. Include edges, isolated points and equality at the error limit. Maximize both signed differences and take the largest value across all shift choices. Retain one maximizing pair, positions and a shared report for every case.

For a fixed report the best possible absolute error in t in the worst case is half the diameter of its feasible set. The midpoint of the extreme feasible parameters attains that bound, even for a disconnected set, when any estimate in [0, 1] is allowed. Therefore D/2 is the minimax error over reports. D = 0 also identifies the signed roughness field. If D is positive, the [strict decrease on upper left contact sites](SharedDepth.md) gives two different roughness responses. D is a parameter diameter, not a roughness error.

## Comparisons fixed before scoring

The primary comparison is Change versus Final at e = 1. Count all strict improvements, ties and worsenings across the 13 fixed positions. Use exact rational comparisons. Report the full table of 260 diameters and the same counts for the other error levels. Compare Levels against Change and Final, and Moved against Change, at every error level. Each position is a design choice on the same constructed surface, never an independent replicate. Do not average over an implicit error or location distribution.

* Levels cannot be worse than Final or Change. Moved cannot improve on Change. With arbitrary independent shifts, Moved also allows any ambiguity of Final because both histories can use the same initial position and error. Located cannot be worse than Final. Each diameter must be nondecreasing with e.
* For a known position let p be the left share of the patch. The final depth slope is 9 − 17p. Check Located against min(1, 2e/|9 − 17p|), with diameter one at zero slope. Test an invented exactly balanced probe separately.
* Compare exact vertex enumeration to an independent elimination of u after substituting t = u + d. Reconstruct all patch averages independently from the original event equations. Verify the existence of every shared report at the maximizing histories, including raw-error feasibility for differenced reports. Check the original masks and totals at endpoints and verify that the signed map stays constant along the path. Stop on any disagreement.

Run `python -B contact/test_position_bounds.py` for [invented controls](test_position_bounds.py) that compare the [vertex method](position_bounds.py) with the [elimination method](position_elimination.py). These controls do not access any film data.

This diagnostic uses the existing synthetic surface only. It cannot establish the quality of a real sensor, pixel visibility or a general advantage for a memory representation.
