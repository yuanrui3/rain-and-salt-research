# What if every visit uses the same uncertain reference?

The [intermittent survey rule](Intervals.md) allows each unknown state to vary independently. Subtracting one uncertain baseline elevation from every survey can violate that assumption. This separate design tests the mathematics of a common error. It leaves the complete-contact test and the independent completion rule unchanged.

## Model

At planned visit i, the response lies in [lᵢ + b, uᵢ + b], where one unknown real offset b belongs to a closed interval [a, c] shared by every visit. The visit-specific ranges can vary independently conditional on b. An unobserved visit permits either state at every offset. Use integer endpoints and resolution τ ≥ 0, with quiet defined by absolute value at most τ. Include equality. Apply the same three-visit follow-up and elapsed-time requirements as [before](Gaps.md).

For the last resolved visit to be i, there must be one offset permitting a resolved value at i and quiet values at every subsequent visit. Compare the exact set to the independent result obtained by widening each observed interval to [lᵢ + a, uᵢ + c]. Require set inclusion. The two results must agree when a = c. Do not assume an observed effect can only shrink.

## Verification fixed before testing

Use no field values. Check every string of lengths one through five drawn from missing, [−2,−2], [−1,0], [0,0], [0,1] and [2,2]. Use resolution one, offsets [−1,1] and [0,0], and an alternating one- and three-tick clock starting at zero. Compare a reverse intersection scan against an independent enumeration of every threshold boundary and one exact midpoint in each intervening region. Evaluate the possible states separately at each chosen offset. Require exact equality including cases that occur at a single boundary. Check sign reversal with reflected bounds, widening to independent offsets, singleton reference bounds, missing visits and invalid inputs. Count strict reductions and retain ties. Counts describe these enumerated cases only.

Do not estimate field errors, rank models or change a study decision. The offset is a single common vertical shift. Rotation, horizontal misalignment, erosion of the reference patch and temporal drift require other models.
