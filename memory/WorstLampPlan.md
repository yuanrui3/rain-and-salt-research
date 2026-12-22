# Does any one lamp angle reverse the average gain?

The [arc comparison](ArcResults.md) found positive mean gains. Here the lamp angle is fixed across all observations in a group. Before scoring, freeze the [same 24 combinations](ArcPlan.md) of replay, prediction material, bend and night group. Use the same clamped endpoints and mean squared response errors. Only the angular reduction changes.

## Decision

Compute the minimum over the closed arc from −90° to 90° of uniform loss minus ordered loss. Require a minimum above 1e-12 for both materials on the 121 two-second collisions at +90° bend. A value below −1e-12 gives a counterexample for that material. Otherwise values within tolerance are unresolved. Report the minimum, a minimizing angle, mean and decision for every combination. Angles are numerical witnesses and need not be unique. Keep the limitations on physical visibility, training data reuse and lighting scope from the arc study.

## Continuous search

For each observation split both signed four-term errors at their cosine zeros. Each squared error on an active interval is a constant plus a cosine and sine of twice the angle. Add its signed coefficient triple at the left boundary and remove it at the right. Average across observations, sort events and accumulate coincident updates before evaluating any positive-width interval. No angle grid is used for the decision.

For coefficients (c,a,b), evaluate both endpoints and the interior minimum if the phase of the negative vector (−a,−b) divided by two lies in the interval. Constant pieces need only endpoints. Select the lowest value, using the earlier angle for exact ties. Integrate every piece and compare the total mean against the archived arc gain within 1e-12. Recompute the minimum at the witness directly from the four original local normals using the local lamp angle. Also compare direct evaluations at −90°, −45°, 0°, 45° and 90° with the sweep. Require absolute agreement within 1e-12. Failed checks block interpretation. This is a floating-point calculation.

Test invented coincident and zero signals, exact cancellation, a boundary minimum, and a positive average hiding a negative interior gain. No new training or held-out nights.
