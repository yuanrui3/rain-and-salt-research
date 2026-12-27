# A conservative sign check retained the training shortcuts but cost extra work

We added a second check to the [geometric liquid calculation](LiquidProduct.md). All 717 proposed liquid shortcuts passed in the synthetic training replay. The check itself required **2,174 iterations**, equal to the number of liquid steps it checked. This version is a correctness control. Counting only the final solver updates would conceal that work. A [sufficient sign test](LiquidScreen.md) reduced the remaining guard work to 928 iterations.

## How the check works

Start with the supplied positive heat as a lower bound. For each discrete step, enclose the duration in hours between the two representable neighbors of the computed quotient. For positive forcing use the shorter duration to lower-bound the heat pulse. For negative forcing use the longer duration. Round the product and then the sum with the previous lower bound down by one representable number at each operation.

To upper-bound the divisor, multiply the longer duration by the positive damping, round upward, add one and round upward again. If the numerator is strictly positive, divide the lower numerator by the upper divisor and round downward. Require a finite positive result at every step. Otherwise return to ordinary iteration.

With the study's finite intermediates, whole-second inputs and separate round-to-nearest binary64 operations, monotonicity gives a lower bound on both the real-arithmetic recurrence and the rounded recurrence. The positivity check is essential for the direction of the division bound. The guard does not bound the error of the geometric endpoint or certify any subsequent interval.

## Results

The [264 boundary probes](LiquidZero.md) produced no guarded admissions. All 88 strictly liquid starts were missed against each reference, so the solver iterated them. There were zero false admissions and zero rime mismatches. Neither comparison showed any coverage or frost discrepancy during the [48-step continuation](LiquidReturn.md), including the starting endpoint. On the recorded platform the additional check used 533 iterations here. The count depends on the original geometric proposals.

The training replay retained 4,265 active updates and 11,808 padded updates before charging the guard. All original state, code and material checks passed. Every admitted liquid path also stayed positive under independent rational and scalar iterations. No elapsed time was measured.

The [plan](LiquidGuardPlan.md) was retrospective. Run `python -B inheritance/test_liquid_guard.py` for the [guard](liquid_guard.py) and [controls](test_liquid_guard.py). The original near-zero failures remain part of the unguarded result.
