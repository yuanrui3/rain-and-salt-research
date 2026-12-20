# How much action history can current coverage recover after a gap?

## Question

A stored surface can change while it is out of view. The [fixed-material test](../motion/ReturnResults.md) checks whether detail returns intact when nothing physical changes. Here a viewer leaves after a stamp and wash and returns after further drying. Can an estimator recover the remaining **signed effect of the stamp** if it remembers both starting films and receives exact current coverage, but misses the intervening amount of drying?

The [existing replay](Plan.md) already showed that one branch can clear first. An [earlier comparison](../footprint/README.md) found two event orders with identical support. We know those outcomes. This is a new finite information calculation on invented losses. Publish these rules before scoring. It does not change a weather split, train a model or infer drying from an image.

## Fixed inputs

Use all 221 sites and both branches of the same replay at 8 seconds, including the stamp at 3 seconds in one branch and the wash at 7 in both. Keep coordinates, seed 100 and the analytic material unchanged. No new stamp, wash, full removal or eviction occurs during the gap. The clock advances to 12 seconds in every case. Replace **only** the cumulative loss between 8 and 12 seconds by a hidden amount k/256 mm, shared across sites and branches, for every integer k from 0 through 96. This spans zero to 1.5 times the original loss. Weight the 97 scenarios equally for the average score. This is a constructed stress range with no assumed field prevalence.

At each site the returned film is max(0, starting film − k/256). Coverage means strictly positive film. The scalar target is the stamped minus unstamped film. Also form the signed differences of analytic roughness and the three normal components at the same registered sites. No averaging across sites before subtraction. The neural and table predictors are outside this information bound. The experiment concerns how much information a predictor receives, independently of its architecture.

## Information and controls

Every estimator knows the starting films, spatial coordinates, elapsed time and loss family. Compare the following partitions of the scenarios.

1. No new observation.
2. The full stamped coverage mask only.
3. Both full coverage masks. This is the primary case and grants the estimator the counterfactual mask as well.
4. Both masks plus a single reading of returned stamped film at its deepest **starting** site. Break ties by the lexicographically first (x, y) in centimetres. Give the integer reading in units of 1/256 mm divided by a step of 16, 4 or 1 and rounded down. Keep all three resolutions. The finest is a one-byte reading for these inputs.
5. The exact shared loss as a positive control.

Also score carrying both starting films forward unchanged and, separately, zeroing their film wherever the matching current mask is clear. Evaluate each policy with the same analytic material on its resulting film and the same three root mean squared response errors. Report these as two fixed policies against the same analytic targets. Never feed k into a policy except through the specified observation. A simulator with the exact forcing can simply apply its known loss.

## Scores and decisions

For each partition report the number of classes, their size histogram and the fraction of scenarios with a unique signed film response given their observation. For each target and class, predict the componentwise average of the signed target vectors over the class. Report the square root of mean squared error over equally weighted scenarios and sites, summing squared normal components before averaging. This is the least possible average error under the specified distribution and unconstrained vector predictions. It follows by expanding around the conditional mean. The mean normal difference does not have to arise from two realizable shader outputs. Count a scenario as uniquely determined if all members of its class have the same signed film field, even if several losses give that field.

Separately report half the maximum within-class distance between two targets, using root mean squared distance across sites. Give the witnessing loss indices in ascending order, breaking exact ties lexicographically. For zero diameter report no witness. Triangle inequality makes this a lower bound on worst-case error for any single deterministic answer to that observation. Do not assume the bound is attainable for vector targets.

The primary question is whether both masks determine the physical response for all 97 scenarios. Answer yes only if the exact film diameter is zero. Report positive and zero material bounds separately. A site wet in both branches can lose the same amount from each and keep the same difference. A change in thickness alone therefore does not prove a change in the signed response. Test whether the exact depth at the chosen site recovers every target. If the deepest site is dry then all stamped sites must be dry under uniform loss. Do not extend the conclusion to spatially variable drying.

## Independent checks and exclusions

The [finite class calculation](class_risk.py) and [invented controls](test_class_risk.py) can be checked with `python -B contact/test_class_risk.py` from the repository root. Before scoring, test invented examples with singleton and repeated observations, different observations sharing a target, equal losses cancelling in two positive branches, clipping at zero, and a three-component response. Verify each partition against direct pairwise observation equality. Check the two extremal scenarios and the original k = 64 replay, and verify that every original endpoint agrees at that loss. Rebuild all states independently from the scalar initial condition and event rules. Compare the analytic shader with the independent scalar wave calculation at every site. Require exact integer film agreement and component errors within 10⁻¹².

For the saved binary targets use exact integer scaling for pair distances and tie decisions. Confirm the mean squared loss using the sum over unordered within-class squared distances divided by class size, then divide by the total number of scenarios and sites. Require the direct and pairwise calculations to agree within 10⁻¹² in the reported root units. Verify that adding information never increases either bound along nested partitions. Keep ambiguous classes, zero results and any failures. Stop interpretation on disagreement. These scores do not establish perceptual loss, optimal sensor placement, physical drying rates or a benefit from learned dynamics.
