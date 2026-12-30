# When another depth cannot identify focal length

In the [foreground example](Parallax.md) focal length was fixed. Now allow it to change, while holding orientation and axial position fixed. Suppose a marker has known camera coordinates (x,y,z) with z positive. The image axes point right and down. A camera with positive isotropic focal length f, lateral shift (u,v) added in eye coordinates and image center c predicts

    c + f ((x+u)/z, −(y+v)/z).

If x and y are both affine functions of z, **all markers on that line can stay fixed under a change of focal length**, even across many depths. For example take x=z/4−1/2 and y=z/8+1/4. Change f to f+d>0 from a camera with no lateral shift. Add (−d/4,d/8) to its center and (d/(2(f+d)),−d/(4(f+d))) to its eye coordinates. Substitution leaves every projected point on the line unchanged. An additional point shifted one unit horizontally from this line at depth four moves by d/4 pixels under that same transformation.

## After allowing the camera to refit

Write r=1/z and q=(x/z,−y/z). For a unit change of focal length, relative center and lateral changes can contribute any constant and any multiple of r on each axis. This is exact because the new focal length is positive and lateral shifts are unrestricted. The smallest sum of squared image discrepancies S is therefore the sum of residual squares from fitting each component of q to 1 and r. With distinct depths S vanishes exactly when both coordinates x and y are affine in z. In particular, two points at distinct depths alone cannot identify focal length under these assumptions.

One independent way to compute each residual sum is to divide the sum of squared three-row determinants of [1,r,q_axis] by the sum of squared pairwise differences in r. Expanding the Gram determinant by minors gives the numerator. Orthogonalizing the last column gives the two-column Gram determinant times its residual sum of squares. The two-column determinant is the denominator.

For an increment d the minimum squared separation is d²S. If each candidate must lie within aggregate Euclidean error E of the same measurement and S>0, their focal lengths can differ by at most 2E/√S. This worst-case bound is attained by choosing refitted candidates at that separation and using their measurement midpoint. A given measurement may allow less.

## Two exposures with a shared focal length

Divide the markers between exposures and retain a common lateral shift. Let each candidate's image center change between exposures by at most H on each axis. The difference of their center changes can reach 2H on each axis, attained by opposite changes. To evaluate the unit focal increment, regress the indicator of the first exposure on 1 and r, and call its residual l. Put h=‖l‖², assumed positive. On each axis let a be the inner product of l with q_axis divided by h. Adding a free center contrast removes h a² of squared error. With the bound, add back

    h max(0, |a| − 2H)²

on that axis. After eliminating the common variables this is the distance to the allowed interval in a one-dimensional least squares problem. Finally, freeing the lateral shift as well as the center in each exposure allows two independent fits.

The constructed points have depths one through seven. Start on the line above. Add one to x at depth four and to y at five. Subtract one from x at six and from y at seven. Assign three points to the first exposure and four to the second in all 35 ways, observing each point once. All depths and lateral coordinates use a common arbitrary length unit.

| Nuisance variables | Lowest squared separation (px²) | Highest (px²) |
|---|---:|---:|
| Shared center and lateral shift | 0.149196 | 0.149196 |
| Center drift up to 1/128 px per axis, shared shift | 0.137714 | 0.147915 |
| Separate centers, shared shift | 0.096994 | 0.147831 |
| Separate centers and lateral shifts | 0.035410 | 0.147684 |

Every relaxation strictly reduced separation for every split in this example. The number of measurements stayed fixed. The calculation excludes changes of orientation, axial position, distortion and visibility. It supplies no empirical noise level or acceptance threshold.

Run `python -B observability/test_focal_support.py` from the repository root with assertions enabled. The rational checks compare the minor formula to direct regression, the center update to within-exposure centering, and the clipped result to fits at the two drift boundaries when the free optimum lies outside the allowed interval.
