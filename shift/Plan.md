# How accurately must two observations of a contact mark line up?

A [recovery example](../site-link/Results.md) lost the link between readings and positions. Here positions are known up to a translation. We ask how much movement of the reference grid is enough to erase a preference for a model that retains contact over one that predicts no response.

[Small shifts can affect change detection](https://ntrs.nasa.gov/citations/19930035733) in other applications. Our [discrete assignment test](../observability/Shared.md) required both models to face the same possible registration. Our [sampling test](../acquisition/Footprint.md) used a particular permutation of material locations. This check varies the registration continuously while keeping the model predictions fixed.

## Fixed material comparison

Publish this protocol before scoring shifts. Reuse the already inspected [paired stamp and omission](../contact/Plan.md). Use times 2, 8, 12, 14 and 16 seconds. Include the true masks and the released neural and fitted table methods. Use the omitted-contact prediction as a zero-response control. Retain the original table construction and all the original physical states. No new storms, fitting choices, held-out groups or changes to the camera, lighting or simulation.

At each grid point use the signed stamped minus unstamped change. Score roughness as a scalar and the shading normal as a three-vector. Use the mean **squared** Euclidean distance to the signed reference change. This differs from the earlier mean distance, so recover the original scores independently before reporting these results.

Keep the 15 × 11 interior sites of the original 17 × 13 grid, including clear sites. Use the outer ring only for interpolation. One spacing is one centimetre. Bilinearly interpolate each branch's analytic scalar or normal components from its grid values before subtraction. Never renormalize the interpolated components. This models linear averaging of a recorded field. It is not a new evaluation of the shader between samples. Allow displacement of at most r grid units in each coordinate, 0 ≤ r ≤ 1.

For each time and channel compare neural minus omission, table minus omission and neural minus table. Both models in each comparison use the **same reference**. Consider three nested registration sets.

1. One translation shared across both branches and all positions.
2. Independent translations for the stamped and unstamped branches, constant across each image.
3. Independent translations for each branch at each position. This is a relaxation that need not be realizable by any camera.

## Exact reduction

Let p and q be predicted signed changes and d the reference change. Subtracting squared losses leaves

    ‖p‖² − ‖q‖² − 2 (p − q) · d.

This is affine in d. On each quadrant of a translation square, the interpolated vectors are bilinear. The paired cost is therefore affine in any one displacement coordinate with the others fixed. Interpolating along each axis in turn expresses its value as a convex combination of vertex values, as in [Belta and Habets, §IV](https://calinbelta.com/wp-content/uploads/2023/12/Controlling_a_Class_of_Nonlinear_Systems_on_Rectangles.pdf#page=3). Extrema occur among coordinates drawn from {−r, 0, r}. With a common shift, sum over sites and branches before taking extrema. With two independent shifts, separate the signed contributions by branch. With local shifts, take each branch extremum at each site separately and then sum. All bounds are attainable within their stated sets.

## Decisions fixed before scoring

Report lower and upper mean differences at 0, 1/4 and 1 for every comparison. A strict preference for the first model requires a negative upper bound, and for the second a positive lower bound. A tie is possible whenever the interval contains zero because the domain is connected. This does not imply both strict orderings are possible. The primary question uses 8 seconds, one common translation and r = 1/4. Do **both** contact-aware methods beat omission on **both** channels for every allowed shift? Also give their direct comparison. Retain every control and failure.

For each strict zero-shift ordering, bracket the first radius where that preference ceases to be strict. Use bisection on the integer grid with spacing 2⁻²⁰. Return the last strict and first non-strict grid points, or report persistence through one. An initial tie has no strict interval. The feasible sets are nested, making the test monotone. Use exact signed integer comparisons on the reconstructed binary endpoint values, including the analytic targets. Compute branch differences after exact conversion. These statements are conditional on those inputs. The radius describes vulnerability to geometric uncertainty, not the accuracy of an instrument.

## Verification

Recheck the original 221-site mean response distances to the printed precision plus 10⁻¹². Verify analytic states and values with the [independent reference](../contact/reference.py). At all three reported radii independently sample the original arrays in floating point, enumerate all 81 pairs of displacement vertices by direct subtraction of squared losses and check extrema to 10⁻¹². Check nesting, exchange of models and branches, interpolation at interior points and both sides of every reported bisection bracket. Require the three methods to tie on all null controls and shared and separate image translations to agree at 12 seconds when the unstamped field is constant. Reject invalid dimensions, nonfinite values and shifts outside the interior margin. Stop interpretation on disagreement.

These are exploratory synthetic comparisons of signed responses. A strict preference over omission does not establish a perceptible mark, a unique site correspondence or a learned advantage in natural materials.
