# Does the mean ranking hold for every high lamp?

The [hemisphere result](LampResults.md) averages a squared contrast over lamp directions. A fixed lamp in a scene asks a different question. Restrict this retrospective check to lamps within 45 degrees of vertical in the same surface frame. Do not choose a different angular range after seeing the data.

Keep both existing field reconstructions, the original masks, both fits, all sites and the four comparisons in [LampPlan.md](LampPlan.md). The primary comparison uses all pairs with eight-bit frost. Interpret a signed gap as higher weight minus lower weight in **mean squared** directional drift. A positive gap means greater drift at higher weight. Report strict signs and zeros, without transferring the RMS tolerance to these squared quantities.

## Fixed directions

Normalize all directions from the recovered binary64 coordinates. Check z > √(x²+y²) for every unnormalized normal before evaluating the quadratic. If the check fails, withhold the high-lamp conclusion for that comparison. Otherwise the fixed lamp lies on the positive side of every normal and clamping is inactive. Let d be the signed four-cell contrast of unit normals. Sum ddᵀ at every site and pair and divide by their count. Subtract the lower-weight matrix from the higher-weight one to form G. For a lamp along (x,y,1) the gap is

    (x,y,1) G (x,y,1)ᵀ / (1+x²+y²),    x²+y² ≤ 1.

Test both signs. A reversal of the previously measured hemisphere sign requires one explicit admissible lamp giving the opposite strict sign. A uniform ranking requires a bound of one strict sign over the whole disk. Otherwise report unresolved. Do not infer a uniform ranking from a grid search. Require the same witness or certificate to work on both reconstruction paths. This is a sensitivity check on a reused synthetic sample. It makes no claim about sunlight probabilities, photorealism or visibility.

The [earlier mixture experiment](../area-average/JointLamps.md) combined intensities from a finite set of sources. Here one lamp moves over a continuous set of directions. We only use the diffuse law and registered normals. The hemisphere average includes lower directions outside this set. Report both a reversal relative to that average and whether **two high directions** give opposite signs. One does not imply the other.

## Rounding and uncertainty

Treat the recovered binary64 directions as exact inputs. Scale each to a common integer denominator and check positive z and z² > x²+y² with integers. For U = 2⁸⁰ truncate each normalized component toward zero in units of 1/U. For integer numerator x and squared vector length L, compute the magnitude by integer square root of floor(U²x²/L). Check k²L ≤ U²x² < (k+1)²L.

Each four-cell vector changes in norm by at most 4√3/U and has norm at most four before and after truncation. The difference in its squared lamp response is at most 32√3/U for unit lamps by the difference of squares. Subtraction of the two averages gives error below 112/U. Allow 224/U for the unnormalized disk numerator since its direction has squared length at most two. Use this fixed margin on both signs and both paths. An exact zero of the truncated polynomial is inconclusive about the underlying directions. Keep such cases unresolved unless separate exact evidence establishes a tie.

## Finite certificate

For each sign multiply the approximate numerator by that sign and subtract the margin. Test strict positivity on the disk with rational arithmetic. Any interior minimum of a quadratic has zero gradient and positive semidefinite Hessian. If singular, a flat line reaches the boundary at the same value. Therefore test the unique stationary point when the two by two quadratic part is positive definite and the point lies inside, plus the whole circle.

Parameterize each quadrant by x = ±(1−t²)/(1+t²), y = ±2t/(1+t²), 0 ≤ t ≤ 1. Multiply by (1+t²)² to obtain a quartic. Express it in the degree-four Bernstein basis. Positive coefficients certify positivity by nonnegativity and partition of unity. This is the standard [Bernstein range enclosure](https://www-home.htwg-konstanz.de/~garloff/reliable-computing-25-pp-024-037.pdf#page=3). Otherwise bisect at the midpoint using repeated pairwise averages. Stop a branch with a nonpositive endpoint, at depth 32 or after 4,096 nodes per quadrant. A stopped branch without a positive certificate prevents a uniform claim. Do not silently relax the margin.

For witnesses test the vertical direction first, the interior stationary points of either sign on either path next, then boundary points visited above, including subdivision midpoints. Sort within each group by increasing rational (x,y). For each sign retain the first direction that clears the margin on both paths. The uniform decision requires complete certificates of the same sign on both paths. Report per-path proof status, effort and any missing common witness. Do not claim extrema from witness values.

## Checks

Before replay, test constructed interior and boundary reversals, a singular minimum, tangency, a zero quadratic, near-zero margins and exhausted searches. Compare the quartic to the original quadratic at rational directions and verify every subdivision identity. Run `python normal-geometry/test_fixed_disk.py` for [the disk solver](fixed_disk.py). At replay independently evaluate the raw four directional responses at each witness at 52 decimal digits without forming G. Require agreement in sign and within 10⁻¹⁹ absolute difference from the truncated normalized quadratic. Verify the unclamped trace against the [previous chord scores](results.txt) on each path. Report failed checks and withhold affected interpretations. Keep all comparison groups and do not choose a different cap after inspection.
