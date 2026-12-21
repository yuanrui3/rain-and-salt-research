# Where would a height texture have to fail?

Imagine a large flat surface with one tiny patch of scuffed material. A single nearly grazing target normal far from the scuff weakens the [global bound](NormalPlan.md) everywhere. Can we certify error just around the scuff? Here is a local version for the same height-difference decoder. This is a mathematical construction with invented inputs.

Walk once around a grid square and add the four signed changes in slope from the original surface to the target. Call the absolute sum C. The same sum for any reconstruction by differences of a scalar height change is zero because it telescopes. This step concerns the change in slopes. The original surface need not itself come from a height field.

For each of the four edges take the component of the target normal's slope assigned to that edge by the [chosen stencil](Plan.md). Let z be a positive lower bound on the target vertical normal components at the contributing sites. Write D² for the sum over these four components of squared differences between reconstructed and target slopes. Cauchy–Schwarz gives C ≤ 2D.

Write H² for the sum of squared Euclidean distances between the two unit normals over the distinct contributing sites. Each site's distance is at most H. When H < z, the reconstructed vertical components are at least z − H. The [cross product inequality](NormalPlan.md#argument) then gives

    H ≥ z(z − H) D ≥ z(z − H) C/2.

Two edge components supplied by one site enter together under the squared slope norm, so this counts the normal distance only once. Rearranging gives

    H ≥ z² C / (2 + z C).

For H ≥ z this holds immediately. Reconstructed upward normals may approach horizontal arbitrarily closely. At least one of the three contributing sites in either stencil must have distance at least the right side divided by √3.

## Can the factor two be improved?

No smaller constant can replace the 2 in this formula for all targets. Use a flat baseline, zero height change and the outgoing stencil. Put slope changes (s,−s) at the lower left, (0,s) at the lower right and (−s,0) at the upper left, with s positive. Then C = 4s and z = 1/√(1+2s²). The squared distance from a normal of slope p to vertical is 2(1−1/√(1+‖p‖²)). Thus

    H² = 2(1−1/√(1+2s²)) + 4(1−1/√(1+s²)).

Dividing by s² and rationalizing gives a limit of four as s approaches zero. Hence H/C tends to 1/2. A smaller positive denominator constant would claim a larger limiting ratio for this very reconstruction. This only establishes sharpness in the small-slope limit for one square.

## Combining squares

Assign each square a nonnegative weight so that at each site the sum of weights of squares using it is at most one. Sum the squared bounds times their weights to bound the total squared normal error from below. Dividing by the number of sites gives a bound on mean squared error. Each interior site contributes to only three squares for a fixed stencil, so uniform weight 1/3 works. An isolated square can use weight one if every other square has weight zero. Do not add results across stencils.

This localization can lose information. For example, a large loop may accumulate many small circulations. No optimality or improvement over the global bound follows. Neither test measures what a player can see. Neither applies to a decoder allowed to insert an arbitrary shading normal after differencing.

Run `python hodge/test_local_loop.py` for the exact small examples. The checks use rational unit directions, compare to explicit height reconstructions, and test the corner assignments, overlap accounting and invariance to adding a distant steep normal. No existing patch is rescored.
