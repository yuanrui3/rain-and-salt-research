# Restoring one history by its median heat

The [weighted display](../return-risk/Results.md) predicts a field at each observation. A later action needs a starting state. We ask which *single* heat to restore in the same interval, keeping the original display partition fixed. This separates a change in the decoder from a change in the partition.

## A common optimum for many possible returns

Condition on a saved record. For every forecast, return time and site of interest, assume the output is constant or switches just once along the record. The switch can differ across coordinates. The initial heat has one common conditional law across those queries. A forecast selected using the discarded heat could violate this assumption.

At one coordinate let the two outputs be A and B. Let A occur with probability p. Assign zero cost for a match and the same nonnegative cost D for either mismatch. Restoring A costs (1−p)D in expectation, restoring B costs pD. Thus the majority output is optimal among those two choices.

Take any median of the conditional heat distribution. For an ordered switch, the side containing the median has at least half the probability. Indeed that side includes either every heat at most the median or every heat at least the median. This also covers an atom exactly on the switch, provided the switch itself returns one of the two adjacent outputs. The same median therefore realizes a majority choice **simultaneously** at every coordinate. It minimizes any fixed nonnegative weighted sum of these expected costs among single heats from this record. Randomizing the chosen heat independently of the discarded value cannot improve the minimum because it mixes deterministic costs.

For uniform real heat the midpoint is a median. Replaying it once gives the optimal in-record choice for symbol mismatches, squared roughness error and squared chord error between unit normals. A midpoint can lie off the 32-bit grid. If the boundaries have integer numerators L and U over M, the midpoint is (L + U)/(2M), computed with one extra numerator bit. The claim permits this rational input. Rounding it back to a 32-bit grid can change the result.

The one-bit weight from [probability replay](../quantile-replay/README.md) makes exactly the majority choice before applying the peak constraint, with the same equality convention. Projecting the choice into the feasible cap can move it away from the actual field at the median. There is no general guarantee that these projected fields still form one history.

## How much can coherence cost at fixed boundaries?

For two Euclidean vectors separated by d, the median replay has squared risk min(p,1−p)d². A completely unconstrained predictor has minimum p(1−p)d² at the conditional mean. Thus the median costs at most twice that minimum. A unit-length or peak constraint can only raise the comparator's minimum. This argument applies to both scalar roughness and oriented unit normals in ambient Euclidean coordinates. Adding over coordinates and records, the median RMS is at most √2 times the optimal unconstrained RMS on this partition. Equality holds for scalar observations with one switch at the middle. If both targets agree the inequality is zero on both sides.

The median can have a larger peak error. On the closed interval it attains the full diameter at a switched coordinate because it always chooses one endpoint output. The smaller peak achieved by a blended display can matter even when the median has low average error. A decoder that changes the partition or returns a state outside this record is outside the comparison.

## Three limits

* **Exact trajectory matching.** With uniform heat and switches at 0.49 and 0.51, the median trajectory occurs only 2% of the time. Either outer trajectory occurs 49% of the time. The median minimizes expected mismatch count, while exact trajectory recovery favors a largest gap between successive switches.
* **A new action.** A later query that differs from its surroundings only between 0.49 and 0.51 changes twice. The median makes a prediction with mismatch probability 0.98. The other prediction costs 0.02. The theorem needs the one-change property for every action being scored.
* **A forced grid.** For the single available grid cell [0,1] with grid points 0 and 1 and switches at 0.4 and 0.6, the interior midpoint gets both majorities. Neither grid point does. With unit costs their respective expected mismatch totals are 0.8 for the midpoint and 1 for either grid point.

These are mathematical examples. They do not establish the one-change condition for new actions in a game.

## Checking the normal constraint separately

For unit normal targets u and v let m = p u + (1−p)v. The Euclidean mean has squared risk A = 1−‖m‖². The best unit normal maximizes its dot product with m, so its risk is F = 2−2‖m‖, including when m vanishes. Hence

    F − A = F²/4.

The correction is per observation and site. Averaging it requires the mean of squared risks. Squaring the pooled mean risk misses one quarter of the variance. For numerical checks at small angles use F = 2A/(1 + √(1−A)) to avoid subtracting two nearly equal numbers. For scalar roughness there is no unit constraint, and the two risks coincide.

Near opposite targets the chord alone can lose precision. At equal weights and angle π−10⁻⁷, computing √(1−A) from the rounded chord gave F ≈ 1.99999990116 in a binary64 check, compared with 1.99999990000 from the target vectors. The new independent check therefore takes the norm of the sum as a separate input and computes

    ‖m‖ = hypot(2p−1, √(p(1−p)) ‖u+v‖).

This follows from ‖u+v‖² + ‖u−v‖² = 4. The two forms address different sources of cancellation. This stress test uses constructed targets. The earlier registered evaluation retained a separate Cartesian agreement check and its original stopping rules.

## Why a one-bit display is still different

Take scalar targets 0.25 and 0.75 with peak cap 0.375. The feasible display range is [0.375, 0.625]. For probabilities p ≥ 1/2 of the lower target, choosing that majority target restores 0.25. The capped one-bit prediction moves to 0.375. Its excess expected squared error relative to the majority is

    p (1/8)² + (1−p) (3/8)² − (1−p) (1/2)² = (8p−7)/64.

The projection improves the average below p = 7/8 and harms it above that threshold, while lowering the largest error whenever both targets occur. This is compatible with median optimality because 0.375 need not be reachable by a single heat. In the one-switch example it is unavailable.

More generally, for a scalar gap d > 0 and d/2 ≤ R < d, projection moves the majority output by h = d−R toward the minority. With p now the probability of the majority, the excess is h²−2(1−p)dh. The crossover probability is (d+R)/(2d). A strict improvement over the majority is possible even when the latter is the best physically attainable choice in this interval.

For unit normals take d as the chord between targets, R as the permitted chord to the minority and h as the actual chord moved from the majority. When projection is active, the excess is p h² − (1−p)(d²−R²). The crossover is (d²−R²)/(d²−R²+h²). Here h generally differs from d−R. For example, with orthogonal targets and cap 1, projection moves 30° from the majority, so h² = 2−√3. The crossover is 1/(3−√3), about 0.789. Using the scalar formula on the original chord instead would give about 0.854 and predict the wrong sign at p = 0.82.

## A channel-wise check on peak error

On this fixed partition every switch is strictly inside a record. At any changed coordinate the median heat takes one of two outputs, while the other occurs on a nonempty part of the same record. Thus its peak error is the distance between them. For roughness the equal blend has radius R equal to half that distance. For unit normals separated by angle θ the equal blend has radius R = 2 sin(θ/4), so the full chord is

    2 sin(θ/2) = 2 R √(1−R²/4).

Both maps from R to the corresponding diameter are nondecreasing over the available angles. We can therefore recover the median peak from the equal-blend peak separately within each forecast, even if a different site wins for every forecast. This check cannot reconstruct average loss.

## When the cost of an error depends on its direction

Suppose predicting the upper side when the truth is on the lower side costs a, and the reverse error costs b. Both costs are positive. Predicting the lower side costs (1−p)b in expectation, so it is optimal when p ≥ b/(a+b). If that ratio is a common τ for all switches, one τ-quantile of heat realizes an optimum for every coordinate simultaneously. The lower set containing the quantile has probability at least τ. If instead the upper set contains the quantile, the lower set has probability at most τ.

A common quantile need not exist for different ratios. With uniform heat and switches at 0.4 and 0.6, set (a,b) to (3,1) for the first switch and (1,3) for the second. The separate optima predict the lower side of the first and upper side of the second. No heat can do this. Their combined expected cost is 1.2, while the best single heat costs 1.8. In this example a median costs 2.4. The main experiment keeps symmetric costs throughout.
