# Can a change of tangent frame reverse the comparison?

A camera can return to the right point on a log and still report the wrong change in its shading normal. A mirrored texture chart may reverse one tangent axis. Subtracting its two stored components from those in another chart treats a change of coordinates as a physical signal.

**First recover the frame from geometry.** Preserve the signed bitangent convention and the same surface point in every branch. The [MikkTSpace interface](https://github.com/mmikk/MikkTSpace/blob/master/mikktspace.h) describes a handedness sign in bitangent reconstruction and the need to match interpolation and decoding. For a capture, decode each normal using the actual rendering convention, normalize it in object coordinates and then subtract. Do not normalize the difference. A common rigid change of coordinates preserves its length.

When that metadata is missing, how much could one uncertain frame change affect the ranking? Below is a sensitivity calculation for an ideal orthonormal basis. It uses the inner-product expansion behind [orthogonal Procrustes analysis](https://web.stanford.edu/class/cs273/refs/procrustes.pdf). It makes no claim of a new alignment method. It concerns one point revisited or a set of points with a shared frame error. Transport between distinct points on a surface, as in [de Haan et al.](https://arxiv.org/abs/2003.05425), is a separate problem.

## One shared uncertainty

At each registered site take wet-first minus dry-first unit shading normals. Subtract the reference contrast from the prediction within each schedule. Write u and v for the resulting three-component residuals under the first and second schedules. Both histories, both predictors and the reference must share the frame within a schedule at each site. Setting the reference contrast to zero throughout instead measures drift itself.

Assume the geometric normal is fixed. Map the second schedule into the first by flipping the second tangent coordinate when s = −1 and then rotating the tangent plane through θ. The normal component stays fixed. Denote this transform by Q. The same s and θ apply to all observations in a patch and to both methods. With fixed nonnegative weights summing to one, let brackets denote a weighted mean. The mean squared drift error for a method is

    L = ⟨‖u − Qv‖²⟩ = C − 2(A cos θ + B sin θ)
    C = ⟨‖u‖² + ‖v‖² − 2 u_z v_z⟩
    A = ⟨u_x v_x + s u_y v_y⟩
    B = ⟨u_y v_x − s u_x v_y⟩.

For the difference L₁ − L₂ first subtract corresponding coefficients. For fixed s the exact attainable interval over all rotations is

    ΔC ± 2 √(ΔA² + ΔB²).

The dot product with (cos θ, sin θ) attains both endpoints by alignment and opposition. Zero amplitude gives a constant. If either handedness is possible, take the larger radius since both intervals have the same centre. For independent patches with known weights, sum their weighted centres and weighted radii. Under one global transform, pool the coefficients before taking the radius. An upper endpoint below zero certifies a smaller squared error for method one throughout the assumed uncertainty set. An interval touching zero permits a tie. A sign change prevents an unconditional ranking.

**When geometry limits the angle**, use both ends of each allowed interval and every interior stationary angle atan2(ΔB, ΔA) + kπ for integer k. The derivative vanishes there. Split arcs crossing ±π before evaluating them. Keep the union of the attainable intervals for the permitted signs. That union can have a gap, so a positive and a negative outcome need not imply a possible tie.

These are extrema over possible conventions. Never select the transform using a withheld response or optimize alignment separately for each method. The calculation does not correct a mismatched site, a different geometric normal, a changing basis within a history pair, or a missing observation.

## Two constructed checks

1. **Overlapping intervals can still yield a strict ranking.** Use one point, zero reference and zero normal components. For method one let both tangent vectors be (0.2, 0). For method two take (0.4, 0) and (0.1, 0). Individually the losses range over [0, 0.16] and [0.09, 0.25]. The cosine coefficients agree and both sine coefficients vanish. The shared difference is exactly −0.09 for every rotation and either handedness.
2. **A single sign can reverse the winner.** Both methods start at (0, 0.1). The second vectors are (0, 0.1) and (0, −0.1). At zero rotation the loss difference is −0.04 with the original bitangent and +0.04 with the flipped one. With rotation restricted to ±60°, the two intervals are [−0.04, −0.02] and [0.02, 0.04]. Either method can win, but a tie is impossible.

Every example vector (t, 0) with two-dimensional t can be realized as the difference of two unit normals with tangent components ±t/2 and equal outward components √(1 − ‖t‖²/4). These are mathematical controls. The [sphere check](ReturnResults.md) and the paper's fixed-frame scores are unchanged. No engine measurement or model ranking follows from them.

Run `python motion/test_frame.py` with NumPy and assertions enabled. The test checks both examples with exact rational components, then independently finds the full-circle extrema using a singular value decomposition of the difference of cross-moment matrices. The floating-point checks include singular cases. They check the formula without certifying a sign near a tie.
