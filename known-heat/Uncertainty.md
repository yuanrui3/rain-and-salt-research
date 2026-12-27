# When every contrast reading matters

The [two-reading guarantee](README.md) assumes that all colder-branch thicknesses are known exactly. Allow even arbitrarily small positive uncertainty in those thicknesses, with unknown common heat inputs, and **there is no fixed limit on the number of contrast readings needed to establish inconsistency**. This is a worst-case statement in exact arithmetic. The distance to feasibility becomes very small in the examples.

## Three readings

Start at heats 0 and 1. Set damping times duration to 1 at each update. At the first two visits, the colder branch has thickness somewhere in [0, 1/4]. At the last it has thickness 1. The three measured contrasts are 0, 0 and 5/16.

Both initial zero contrasts require the heat gap to halve twice, from 1 to 1/4. At the last visit the contrast would be 1/4, below 5/16. Yet deleting any one contrast restores feasibility **without deleting a cold thickness interval**.

| Contrast omitted | Cold thickness at visit 1 | Cold thickness at visit 2 | Heat gap after visit 2 | Last contrast |
|---|---:|---:|---:|---:|
| First | 1/4 | 0 | 5/16 | 5/16 |
| Second | 0 | 1/8 | 5/16 | 5/16 |
| Last | 0 | 0 | 1/4 | 1/4 |

The allowed inputs are shared within each pair of histories. Different explanations can use different inputs. If the actual heat pulses and the colder initial heat are known, replay determines the cold trace and this example no longer applies.

## Any number of visits

For n ≥ 1 choose 0 < ε ≤ 2⁻ⁿ. Keep the initial heats and damping as above. At the first n visits retain cold thickness intervals [0, ε] and measure zero contrast. At visit n + 1 fix the cold thickness to 1 and require contrast (1 + ε)/2ⁿ.

Write d for the incoming heat gap and q for end-of-step cold thickness. Then the contrast is min(d,q) and the next gap is half the sum of d and the contrast. With all n zero readings, the gap entering the last step is exactly 2⁻ⁿ. This contradicts the last reading.

If the last reading is deleted, take every earlier q to be zero. If an earlier reading j is deleted, take q = ε / 2^(j−1) at j and zero at the other early visits. At j the incoming gap is 1 / 2^(j−1), so the unobserved contrast is q. Its contribution to the gap entering the last step is q / 2^(n−j+1) = ε/2ⁿ. This gives exactly the required final contrast. Each selected q is attained by applying the same pulse −q minus the previous colder heat to both branches.

Every single deletion restores feasibility. Every smaller subset of contrast readings is therefore feasible too. If instead all early cold thicknesses are fixed at zero, the same incompatible final observation alone certifies failure.

The gap between required and achievable final contrasts with all observations is ε/2ⁿ. Allowing that much downward slack on the last contrast already removes the contradiction. The construction establishes no lower bound on storage for a noisy physical sensor.

## Checks

The [follow-up design](UncertaintyPlan.md) uses invented trajectories. Run `python -B known-heat/test_uncertainty.py` from the repository root. Direct rational stepping verified 477 single-deletion witnesses over eleven lengths up to n = 64 and three choices of ε per length. A separate interval check resolved all 3,060 subsets through n = 8.
