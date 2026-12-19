# Can the last shared film disappear before the action effect?

This is a synthetic diagnostic of a possible scoring failure. The [footprint study](../footprint/README.md) compared two event orders and verified controls with the stamp omitted. We know those outcomes. Here we keep event times fixed and measure the stamp against its omission. We set the following checks before computing the new comparison. No new weather or calibration group is involved.

## Intervention and clock

Use the original 221 fixed positions. Start with 0.25 mm for y ≥ 0, zero elsewhere. At 3 s add 0.5 mm inside the centred ellipse of radii 6 and 4 cm in the contact branch only. At 7 s halve the film on x ≤ 0 in both branches. From 8 s remove 1/16 mm per second, clipped at zero. At 14 s remove all film. Evict the contact record at 16 s. These are separate events. Evaluate 2, 3, 7, 8, 10, 12, 13, 14 and 16 s from the same start. Check one uninterrupted skip and 2, 4 and 8 equal partitions with no intermediate frames. Use events in (start, end].

Compare every endpoint with an independent integer formula in sixteenths of a millimetre. Check the record flag separately. Require exact agreement. The signed physical effect is contact minus omission. Report its all-site mean, the number changed and the counts with shared film, unequal support and both clear. Check for any change outside the ellipse. The deliberately wrong model omits the stamp from both branches. Report its pooled endpoint MAE over both branches and MAE of its signed action effect over all sites. The exact replay must have zero error on both.

## Surface measurement

Use the registered UV centres, phase seed 100, original analytic material, original network and training-only fitted table. Film thickness in millimetres supplies the synthetic material input numerically. Each branch uses its own true binary mask. Independently check the analytic appearance by scalar wave evaluation. Keep geometry and coordinates fixed. No occluders or photographs enter this fixture.

Compare the network, table, network with internal state held at its midpoint, base envelope alone and a network receiving the omitted state in both branches. The midpoint and base controls still receive the true external envelope. For each method report absolute endpoint error averaged over both branches and error in the signed contact-minus-omission response against the analytic reference. Use absolute differences for roughness and Euclidean vector distance for normals. Subtract the two signed normal changes before taking the length.

Report signed-response errors over all sites, both-positive sites, and sites positive on only one branch. Both-clear sites must give the exact base. Unavailable subsets have no mean. Reconstruct each all-site mean by weighting the subset means by count. For the network, also compare the fixed set of affected sites with shared positive film at both 8 and 10 s. Do not interpret changes across different subsets as local trends. Require 1e−12 absolute agreement on material checks.

## Expected failure and limits

The primary probe is 12 s. If the shared subset is empty while the all-site action error of the model that drops contact is positive, a shared-only report cannot certify recovery. Check whether all action error then lies on the unequal-support subset. Compare with the pre-contact, removal and eviction controls, which must have zero action contrast. Retain failed checks and all material controls. A missing subset is never evidence of a tie. No significance tests, training, model selection, engine performance or perceptual claims follow from this one constructed trace.
