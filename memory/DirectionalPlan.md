# Does the order flag help along every common normal direction?

A lower [mean normal distance](../forecast/README.md) need not imply smaller error in every component. The [projection analysis](../cancellation/ProjectionPlan.md) concerns cancellation within an interaction. Here we compare two fitted predictors directly. This is a retrospective protocol on inspected synthetic training nights. Publish before computing matrices.

## Fixed comparison

Keep the same [eight-bit forecasts](OrderPlan.md), folds, registered sites, reference endpoints and groups. Primary group is the 121 uniform collisions at two seconds. Also report the remaining 391 and all 512 at each of two and ten seconds. For each predicted endpoint pair evaluate the analytic and frozen neural materials separately. Targets always use the analytic material.

For each order at each site let e be the predicted change in the three components of the tangent-space normal from parked to idling minus the corresponding true change. Use all 64 sites and both orders with equal weight. No centering. For forecast f define M_f as the group mean of e eᵀ. Form D = M_uniform − M_ordered. For any fixed unit vector q, qᵀDq is the gain in mean squared projected response error. Its minimum and maximum are the extreme eigenvalues of D. The direction is shared in local coordinates across the group. This does not test a world-space light, visibility, clamping or a direction chosen separately per site.

## Frozen decision and controls

Require the smallest eigenvalue to exceed 1e-12 for **both** analytic and neural predictions in the primary group. A minimum below −1e-12 supplies a counterdirection for that material. Otherwise a minimum within the tolerance is unresolved. Report all three eigenvalues and trace for every group and material. If the trace is positive but the minimum negative beyond tolerance, explicitly report the reversal. No direction search on held-out storms.

Check that both individual matrices are positive semidefinite to 1e-12. Match the pooled neural mean Euclidean distances to column normal of the [archive](../forecast/results.txt) within 1e-10. Verify the collision IDs and recover pooled matrices by weighting the subsets. Check every eigenvalue by projecting the original paired residuals onto its eigenvector and averaging the squared differences of projections between prediction and target for each model before subtracting model scores. Require absolute agreement within 1e-12. Test positive trace with a negative minimum, rotation invariance, a rank-deficient tie and strict improvement on constructed arrays. Stop interpretation on any failed check.
