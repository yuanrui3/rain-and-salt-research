# How far can all twelve weights move together?

[Plan](LampCohortRadiusPlan.md) · [Exact margins](lamp-cohort-radius.txt) · [Calculation](lamp_cohort_radius.py) · [Independent check](test_lamp_cohort_radius.py)

The [one-pair sweep](LampCohortShift.md) gives a specific change that defeats the reversal. Could several smaller transfers defeat it with less total movement? For the stored synthetic responses, the first possible failure lies in a bracket only 10⁻¹⁰ wide in total weight.

* At total variation distance **at most 0.0018127586** from equal lighting, every mixture preserves both signs in all 201 phases.
* At **0.0018127587**, a transfer from lamp 7 to lamp 5 at phase 83 fails the retained-site test. The changing-set mean still rises.

Distance here is half the sum of absolute changes to the twelve normalized weights. The bracket describes a numerical decision with a 10⁻¹² threshold on these particular signed intensities. The digits identify the test case. They do not specify tolerances for physical lighting.

## Why checking vertices suffices for this bound

For radius t ≤ 1/12, a transfer of t from any donor to any recipient is feasible. Any allowed change can be decomposed into transfers from donors to recipients totaling at most t. Divide each amount by t to get the weights of a convex combination of full transfers. Give the unused fraction to the original mixture. At zero radius only the original mixture is needed.

Each margin is a weighted sum of absolute values of linear functions, minus the tolerance. The coefficients can be negative, so checking actual margins only at full transfers need not suffice. For a positive coefficient replace |x| by s x, where s is the sign at equal lighting. This is a lower bound even if the sign changes. Keep negative coefficients times |x| unchanged. The resulting lower bound is concave, so every convex combination has a bound at least as large as the minimum at the tested vertices.

The archive uses conditions 0 and 1 for the lower bound and actual increase margin, and 2 and 3 for the lower bound and actual decrease margin. A strictly positive numerator certifies the corresponding inequality. The independent calculation starts with actual magnitudes and subtracts the penalty for each sign change. Both use exact integer arithmetic after fixing binary64 differences.

[An exact calculation](LampCohortExact.md) closes the bracket for the archived inputs.
