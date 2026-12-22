# Can a fitted eight-bit forecast beat the order-blind oracle?

This retrospective comparison connects the [cross-fitted forecast](../forecast/Plan.md) to the [shared-pair oracle](RadiusResults.md). Earlier marginal errors and the oracle intervals are known. Freeze this protocol before combining predictions and intervals. Use only the same 512 synthetic training pairs. No held-out storms or new fitting choices.

## Comparison

Reproduce the eight-bit uniform and ordered forecasts with the original four folds, canonical weather, regression, clipping and solver-specific fits. The ordered code trades one frost bit for a correct chronology flag. Verify archived scalar response errors before interpreting new scores. Neither forecast is refitted on collisions alone.

For each night and order, form the signed response to idling versus parking from both predicted endpoints. Use the analytic material on both predictions and references at the same 64 sites. The vector contains frost change and each roughness change divided by eight. Take the Euclidean distance between predicted and reference vectors separately per order, then the larger distance for the night. Never mix orders before computing distances.

Use exactly the 121 uniform byte collisions for each replay, verified against [archived IDs](radius.txt). Let U and O denote uniform and ordered losses. Let L and H be half separation plus the archived lower and upper excess respectively. Check identical uniform endpoints within each collision and U ≥ L within 1e-10. Verify distances independently from scalar differences and mean squared roughness differences. Any failed check suspends interpretation.

## Decision

Primary question at two seconds: does the ordered predictor beat even a per-night oracle that knows both targets but must use one shared frost pair? Require mean O below mean L by more than 1e-10. If mean O exceeds mean H by more than 1e-10 report worse. Otherwise report unresolved. Repeat at ten seconds separately. Report all four means and counts by the same interval rule per night. An improvement against fitted U alone does not establish the primary claim.

As a selection check report mean U and O on the other 391 nights and on all 512, verifying the weighted reconstruction. Byte collisions favour allocating a bit to order by design. Report any loss outside that subset. No claim about visual quality, noisy flags or generalization to new climates.
