# Does the shading result depend on knowing where the ice is?

The [original comparison](../penalties/README.md) supplied the surface coverage of the reference simulation to every prediction. That isolates the response to the predicted frost input. A renderer driven entirely by a saved simulation might instead calculate both coverage and frost from its predicted state. Does the change in material drift survive that substitution?

## What stays fixed

Reuse the same 164 previously inspected training pairs, the same four folds, the same two schedules and the pre-existing predictions for the lower interaction weight (main), higher weight (both) and coarse physical control. Regenerate them only by the [original replay](../penalties/trace.py) with its comparison against the archived scores. Verify that scoring leaves all three prediction arrays unchanged. No changes to features, weights, states, clipping, sites, seeds, measurement precision or storm eligibility. Use no other groups. The reference-coverage outcomes are known. This is a retrospective sensitivity study.

## Intervention at the material interface

Use the original [packed interface](../shelter/check.py). For thickness x in mm let s(u) = v²(3−2v) with v clipped from u to [0,1]. Define

    c = floor(255 s(x / 1.25) + 0.5)
    g = s((c / 255 − 0.04) / 0.90)
    f = floor(255 × 0.85 × rime × s(x / 1.6) + 0.5) / 255.

Always evaluate the target using the ten-second reference state, its own g and f, and the analytic material. Repeat this same target for both schedules. For predictions hold the packed frost f fixed within each cell. Change only the source of g.

* **Reference** uses the reference value for the corresponding weather history, shared across schedules.
* **Predicted** computes g from the very same predicted physical state as f, separately for each history, schedule and arm.

Run the original frozen neural material in both conditions. Use the analytic material on the same predicted inputs as a control for both conditions. In all cases keep the per-site phase, 16 registered coordinates and seed 100. Do not replace the internal frost feature by the product g f. The mask multiplies the residual envelope. Full suppression must return the dry default. No new mask estimator is trained.

## Primary result

Let D be late minus early of the wet-first minus dry-first response for one pair and site. Compute RMS drift over all pairs and sites, using absolute length for roughness and Euclidean length for three-component normals. Under Predicted coverage with the neural material, compare higher minus lower weight in each RMS drift. The original direction survives only if both differences exceed 10⁻⁹. A difference below −10⁻⁹ reverses that channel. Keep all other differences as ties. Report each sign, even if the joint result fails. The input thickness drift is unchanged by construction.

## Secondary quantities and controls

1. For each arm, mask and material, give both drift values and mean absolute response errors against the analytic target, with equal weight over schedules, pairs and sites and Euclidean length for a normal difference. Also report mean endpoint errors including both histories. The coarse and analytic controls face identical observations. Keep ties and all dry pairs.
2. For each arm count the 656 prediction cells where g differs from reference, where a positive g replaces zero and where zero replaces a positive g. Count the 328 histories whose predicted g changes with schedule. Use exact comparisons on g after clipping. Count a change in a saturated input code separately from a change in g by reporting the total number of unequal codes. Do not call a coverage difference a visible error.
3. For each material, arm and channel let R be the drift field with reference coverage, P with predicted coverage and G = P−R. Report mean squared length of G and twice the mean dot product of R and G. Their sum is the change in squared drift. Report how each term contributes to the higher-minus-lower comparison by subtracting the two arms' terms. Use squared units for attribution and RMS for the primary decision. Keep the mixed term even if negative.

For each channel evaluate the higher-minus-lower contrast under both mask sources on both renderers. Label the drift directions using the primary tolerance in every condition. Keep the analytic rendering of predicted inputs separate from the analytic target. With the upstream state and mask source fixed, compare the analytic and neural directions directly. A shared sign alone does not quantify how much of the decision depends on the network.

## Independent checks and limits

* Recover all six reference-coverage neural drift values and all corresponding endpoint and response errors from [the stored report](../penalties/weather.txt) within 10⁻⁹ absolute. Check the branch order and reference target using the replay inputs.
* Independently compute coverage, frost and signed differences using scalar formulas. Check byte codes exactly, masks to 10⁻¹² and all material scores and squared terms to 10⁻¹⁰ absolute. Independently check the material output under the mask change by using raw neural or analytic corrections before normalization. Verify every count, sign and closure identity.
* Include constructed controls for both saturation plateaus, a positive mask on zero frost, a change only on a dry reference, orientation reversal, a cancelling cross term and an interval with identical masks. Reject deliberate substitutions of the reference mask for a predicted one when the fixture differs, a target that changes with schedule and accidental exclusion of suppressed sites. Stop on disagreement.

Run `python -B coverage/test_mask_scores.py` from the repository root for [constructed checks](test_mask_scores.py) of [the measurement functions](mask_scores.py). No storm scores enter those tests.

This is one alternate source of an existing shader input. It neither simulates moving geometry nor validates the coverage rule on measured ice. A repeated direction cannot establish that the neural component caused it. No new models or unseen test storms enter the experiment.
