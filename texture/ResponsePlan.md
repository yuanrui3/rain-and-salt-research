# Does the smaller encoding preserve the response within each weather order?

Publish this plan and the constructed checks before calculating the response losses on the archived states. The [interaction results](InteractionResults.md) are already known, including the failed primary reversal criterion. The [identification example](../heat-action/ActionBounds.md) gives a reason to inspect an additional quantity. This is a retrospective follow-up with no held-out claims, training or model selection. It does not alter the earlier decision.

## Population and estimand

Reuse [the original replay](replay.py) without changing any frost input, target, payload, projection or sample location. Compare only offset and full. Use all 512 synthetic training nights, both weather orders, parked and idling with automatic defrost, all 64 registered texel centers and all eight tiles. Retain clear sites. Evaluate the two-second replay first. The ten-second replay on the same nights is a sensitivity check. These are texture encodings on synthetic surfaces. No new comparison of neural networks or measurements of visible quality is intended.

At each matched night and site subtract the parked prediction from the idling prediction and subtract the corresponding target change. Denote these signed response errors in the two weather orders by d₁ and d₂. For normals use three-component differences in a fixed frame, without normalizing the differences. For roughness use scalar differences. Average squared lengths equally over nights and sites within tile. Pool by the arithmetic mean over tiles.

Report both order-specific losses, their mean A, the common component S = mean ‖(d₁+d₂)/2‖², and the existing E and I from the [interaction protocol](InteractionPlan.md). Check the identities A = S + I/4 and I/4 ≤ A ≤ 4E. The tighter common-target bound in the identification example does not apply to this replay.

## Comparison and verification

The primary question is whether offset has lower pooled A than full for normals at two seconds. Report the signed difference offset minus full, the number of lower, tied and higher tiles, and both order-specific differences. A difference strictly below −10⁻¹² counts as lower, one above 10⁻¹² as higher and all others as ties. Evaluate unrounded numbers. No tile-count threshold, significance test or new reversal claim. Give the same summaries for roughness and for both ten-second channels as descriptive controls.

Run test_response_loss.py on invented inputs first. Reuse both [readers](registered.py) and the two independent reference evaluators. Form the primary response by subtracting changes and the second calculation by expanding endpoint squared errors and dot products. Compare all six scores between paths within absolute 10⁻¹², require identical signs under the decision rule for every tile and pooled comparison, and compare E, I and repair counts to the published replay. Check the original four-branch ordering against the frost inputs. Retain every failure and stop without a ranking on disagreement. Run from the verified protocol twice and require identical reports before release. Do not infer a cause from the decomposition or interpret the smaller payload as evidence of equal resources.
