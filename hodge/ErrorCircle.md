# Even the error lengths can agree

The [first counterexample](PoleWitness.md) showed that identical compressed streams can call for opposite corrections. In that example, a decoder given the size of the missing error might distinguish the cases. We can remove that distinction too.

**Even if the decoder learns the exact length of every normal error, it cannot always decide whether restoring a known vertical normal will improve the change between branches.** This is an existence result for the four-record construction in ideal arithmetic. We also check finite streams with binary32 error reports.

## Two originals at the same distance

Use the same two border coordinates and four observations as in the [construction](VisitExample.md). Set h = 1/16, a = 7h and b = 3h/8. Both histories start with (0, 0), (a, 0), (a, b). The omission branch ends at (0, 0). Compare two possible endings (0, t) on the stamped branch.

| True angle t | Second residual t − b | Error before correction | Error after correction |
|---|---:|---:|---:|
| b/4 | −3b/4 | 2 sin(b/8) | 2 sin(3b/8) |
| 7b/4 | +3b/4 | 2 sin(7b/8) | 2 sin(3b/8) |

Here n(t) = (−sin t, 0, cos t). The errors in the table are lengths of the local signed response error. The first coordinate sets the final scale. Both second residuals are strictly inside the same quantization bin, since 3b/4 < h/2. Both action inputs have the same unset flag at that coordinate. The decoder recovers n(b) on both branches there. The decoded raw response is zero in either case.

The omission branch is unchanged across examples. On the action branch both possible final normals are the same chord distance from n(b), and the inputs agree at every other site and time. Consequently **all pointwise endpoint error lengths agree between examples**. Restoring the first endpoint to n(0) increases response error in the first row and decreases it in the second. The conclusion concerns the choice between the two responses. A decoder with additional directional information can distinguish the cases.

In [the finite test](test_error_circle.py), each branch uses 956 bytes for Commit and 112 for flags. For this diagnostic alone we append 4 × 221 binary32 chord lengths, another 3,536 bytes per branch. We check identical byte strings across examples at nine scale and offset choices. We check the trigonometric expressions numerically. No assumption of bitwise equality of unrounded floating-point norms is needed.

## Exactly what the lengths constrain

Suppose only one original endpoint is vertical. Call its known error e, decoded minus original. Let m be the other decoded unit normal and n its unknown original. Suppose we are given the exact chord length r = ‖m − n‖. The difference between corrected and raw squared response error is

> Δ = 2 e·f − ‖e‖², where f = m − n.

The identity holds whichever branch we correct. Since both m and n have length one, m·f = r²/2. Define a = r²/2, s = r √(1 − r²/4), and w = e − (e·m)m. The feasible f are a m + s v for unit v perpendicular to m. Thus Δ lies in the interval

> r²(e·m) − ‖e‖² ± 2s ‖w‖.

Taking v along and against w attains the two ends. When w or s vanishes the interval is a point. The derivation uses the full unit sphere. The smallest possible vertical component of n is (1 − a)m_z − s √(m_x² + m_y²). If this is positive the whole circle is upward. An unset flag may exclude the pole itself. For a nondegenerate circle that removes at most one point and does not change the infimum or supremum.

Both examples above lie in the plane of e and m, attaining opposite ends of this interval. That statement uses the exact ideal error radius. The geometry alone does not guarantee that arbitrary points on another such circle would reproduce the observed bytes. A strictly negative upper bound guarantees improvement. A positive lower bound would guarantee harm. If the bounds straddle zero, additional constraints may still decide the sign.

### A limit on detecting harm

If m and every normal on the circle point above the horizon, the lower bound is at most −‖e‖². Thus the circle alone cannot certify that restoration increases the error in the response. Individual directions on the circle can still give an increase.

For e = 0 the change is zero. Otherwise e points below the horizon because it is a unit vector minus the pole. If e·m ≤ 0, the center of the interval is already at most −‖e‖². Now suppose e·m > 0. Let λ be its elevation, φ its angle to e, and θ the angle from m to a possible original normal. Then λ ≤ φ < π/2. The smallest vertical component on the circle is sin(λ − θ). Positivity implies θ < λ. The point on the circle nearest the direction of e makes angle φ − θ with e. At that point e·n ≥ e·m, hence 2 e·(m − n) − ‖e‖² ≤ −‖e‖². This bound is for the full circle, before applying any additional information in the bytes.

## Reproduction and scope

Run `python hodge/test_error_circle.py`. Besides the byte examples it checks 380 circles, including zero and diameter chords, against independently parameterized rotations. The equal-radius construction extends beyond the restricted arc used in the [earlier minimax example](PoleRadius.md), which assumed t ≤ b.

The needed directional quantity is the projection e·f. A writer with only one branch generally lacks the other branch's error. The construction does not bound the performance of a joint encoder or establish an effect visible to a player.
