# How reliable must an order flag be to help predict the effect of defrost?

An earlier [five-bit comparison](../forecast/README.md) favoured saving four frost bits and one weather-order bit over five frost bits. [Reversing the order flag everywhere](../chronology/README.md) damaged the prediction. In between, how much does it matter **which errors happen together**? If both alternative histories are reconstructed with the same convention, their flags might both be wrong. If one history has an ambiguous timestamp, only one might be wrong.

This is a retrospective input-sensitivity study on the same 512 synthetic training nights. The two extreme flag conditions and both frost-only baselines are known. Publish this design and invented checks before calculating the mixed predictions or thresholds. Keep the reserved storms untouched. No new fitted representation, model selection or measured failure rate.

## What is held fixed

Require the original [forecast](../forecast/Plan.md), [sign](../forecast/Signs.md) and [ablation](../chronology/Plan.md) checks. Fit Combined and the five-bit adaptive and uniform baselines separately on each original fold and replay step as before. Keep the other 384 nights for fitting, with no evaluation night in scaling, cuts, features learned from observations or regression coefficients. Use the original two-second and ten-second exports separately. Preserve the saved frost readings, initial conditions and canonical weather. Change only the query flag. Within a history both actions use that same flag. Keep the original targets. This deliberately simulates unreliable order metadata, with no change in weather or training.

For each night construct all four records from the forecasts with correct and swapped flags. The first index indicates a wrong flag for rain first, the second for cold first. Thus 10 uses the swapped rain-first outputs and the correct cold-first outputs. Each branch includes both parked and idling outputs after 180 seconds. Score the four records separately **before** averaging any errors.

## What to measure

The primary loss is mean absolute error of the interaction, the effect of idling relative to parking after rain first minus the same effect after cold first. Compare against adaptive five-bit frost alone at two seconds. Repeat for ten seconds and uniform five-bit frost. Descriptive outcomes are absolute endpoint error, absolute action-response error, registered roughness and normal interaction error, and one minus balanced sign accuracy. Keep the [ablation definitions](../chronology/Plan.md) including 64 sites, fixed analytic targets, frozen neural material and Euclidean distances between vector contrasts. Keep all nights for error, and give the 486 positive and 22 negative nights equal total weight for sign loss. Keep the four unresolved nights out of sign scoring only. Apply the original sign tolerance.

## A fixed marginal error probability

Each saved history has probability p of a wrong flag conditional on its night, with p = j/1024 for j from 0 through 512 inclusive. This is an assumed reliability grid, not a count of altered labels. Both flags have the same marginal. Let q be the probability that both are wrong. Then the weights of 00, 10, 01 and 11 are 1−2p+q, p−q, p−q and q. They sum to one, and 0 ≤ q ≤ p. No independence across nights is needed.

For losses L on a night, the expectation is

    L00 + p (L10 + L01 − 2 L00) + q (L11 − L10 − L01 + L00).

Compute the signed coefficient of q before aggregation. Compare five cases.

* Exclusive errors (q = 0), independent errors (q = p²) and shared errors (q = p) use the same rule on every night.
* For the largest possible mean loss, set q to p where its coefficient is positive and zero elsewhere. Reverse this choice for the smallest possible mean. These are feasible sharp bounds when pairing can vary by night. They use scored losses to diagnose sensitivity and cannot be deployed to choose a pairing.

Report each loss separately. The two bounding laws can differ between losses, replay steps and nights. Never combine their choices into a claim about a single joint scenario.

## Decisions and checks

* For every method, step and loss report the base loss, frost-only comparator, the three polynomial coefficients for each case, the expected loss at p = 1/10 as a separate illustration, and the first grid index at which the order-aware model no longer improves by more than 10⁻¹⁰. Report zero if already lost and none if always better. Count all changes in advantage along the grid. Do not assume monotonicity.
* Primary question: is there a grid point where the independent pairing still beats adaptive frost, but the worst permitted pairing does not? Report the first such point and count. Also ask whether exclusive and shared errors give opposite strict rankings at the same p. Treat differences within 10⁻¹⁰ as ties. Publish negatives and ties.
* Reproduce both original ablation extremes and the frost-only forecast scores first. Require the direct branch construction to match evaluating the mixed query inputs under unchanged training normalization and the independent fit. Recompute materials with the alternate renderer. Reproduce prior sign counts and check no group leakage.
* Independently average the four losses with explicit probabilities. Check a common q against the two homogeneous endpoints and the independent point against their convex mixture. Exhaust all extreme pairings on small invented night sets. Verify the coefficient of q vanishes for endpoint and action errors because they average separate branch losses. Require all five curves to agree there within 10⁻¹⁰. Include synthetic examples with ties, a reversal, mixed coefficient signs, and nonmonotone preference. Stop on disagreement.

Use the original numerical checks and tolerances to validate the input predictions. Require independent probability calculations to agree within 10⁻¹⁰ and to give identical grid decisions. Record minimum distances from the decision boundaries. If the independent fit changes a sign classification or a threshold, disclose the discrepancy and leave that comparison unresolved. Use the original archived fit recipe for the main report.

A loss increase reflects reliance on a supplied cue under a specified fault model. These cases do not estimate the reliability of any particular system or imply that one bit suffices for longer event histories.
