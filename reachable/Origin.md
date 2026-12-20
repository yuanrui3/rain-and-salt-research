# Can reversing two events produce the threshold example from one initial state?

The [reflected update example](Near.md) chooses the two heats entering a cold block separately. We now require a single initial state, a common prefix and the same two weather events in opposite orders. We also ask how much error in the initial heat or the shared rounding threshold can destroy the sign reversal. This is an existence and sensitivity test on the [published cell](../transition/cell.py). It cannot estimate prevalence in storms or visibility on a surface. No sampled storms, fitting or material evaluation enter the design.

## Fixed history

Use offshore 0, fetch 1/2, water 1 °C, clouds 0, wind 0, humidity 80% and extra frost 0 throughout. Use the following events. Time is in minutes and air temperature in °C.

| Event | Time | Air | Solar proxy | Precipitation input |
|---|---:|---:|---:|---:|
| Prefix | 8 | 1 | 0 | 0 |
| W | 8 | 1 − 35.36/11 + ε | 0.1 | 1 |
| D | 8 | 1 − ε | 0 | 0 |
| C | 32 | −3 | 0 | 0 |

Compare prefix, W, D, C against prefix, D, W, C. Use ten-second updates through the first three blocks, then compare 8 + 24 against 24 + 8 over C. Compute the wet-first value minus the dry-first value, then the first schedule's contrast minus the second's. Use the same frost map and half-up rounding as in the earlier example. These inputs include endpoints of parameter intervals. We make no distributional claim about the random generator.

## Choosing the initial heat analytically

While liquid, each of the first three events maps heat H to ρH + (1−ρ)E with E = a/b and ρ = (1 + b/360)⁻⁴⁸. The wet precipitation is frozen in the rate formula. Thus all three have the same b. At solar proxy 0.1 the smoothstep is 0.648 and the radiation term is 15.36, compared with −20 in darkness. The temperature offset cancels that difference. Write E₀ for the prefix equilibrium and g = 11 × (3.6/306) / b. W and D have equilibria E₀ + gε and E₀ − gε respectively.

Let h★ be the unique initial heat in [0.16, 0.17] whose first schedule over C gives exactly half a code of frost. Begin with rime zero and initial heat

    H₀ = E₀ + (h★ − E₀) / ρ³.

Then the proposed entries to C are h★ − m and h★ + m, with m = (1−ρ)²gε. Verify positivity, monotone liquid cooling through the prefix and both permutations, and containment of both entries in the earlier interval for every 0 < ε ≤ 1/8. A departure from this regime invalidates this construction. Establish the small-ε limit analytically and check the unrounded sign with the [existing derivative argument](Near.md). The shared initial heat must stay fixed as ε changes.

## What counts as robust?

For the exact H₀ and half-up quantizer, derive the full interval of common initial heat perturbations preserving the first-schedule (1, 0) and second-schedule (1, 1) readings within the earlier interval. State endpoint inclusion. At zero initial error, derive the interval of common threshold shifts preserving the same readings. Use floor(255F + 1/2 − τ) with a single τ for all four readings. Also give the joint condition for all |δH| ≤ r and |τ| ≤ t, using monotonicity at the endpoints. These are deterministic perturbations, without any probability model.

## Tests and decision

For a finite computation, replace h★ by the midpoint after 80 rational bisections of the same bracket, once for the entire family. Use ε = 1/8, 1/128, 1/2048, 1/32768, 1/524288 °C. Report each entry separation, thickness drift, rime drift, continuous frost drift, encoded drift and the two one-variable symmetric tolerance suprema. Bound the error from using the midpoint. The primary test requires negative continuous frost drift and exactly +1 code for all five ten-second cases. Verify the affine solution against direct rational updates and against vector states to 10⁻¹², with exact code agreement. Require the simultaneous perturbation test at one quarter of both tolerance suprema to pass. Test each tolerance separately at twice its supremum and require a failed guarantee. Include false and exact-tie cases in tests of the tolerance logic.

Keep the same initial condition for every control. Use ε = 0 as the equal-equilibria control and negate each nonzero ε to check sign symmetry. Repeat the positive grid with two-second and continuous replay through the first three blocks, leaving both coarse schedules over C unchanged. Report any lost reversals without recentering H₀. Keep all failures. Publish this design before evaluating the weather family.

### Computing the threshold guarantee

For a requested integer k and a reading z in code units, rounding to k requires z − k − 1/2 < τ ≤ z − k + 1/2. Use the largest attainable z for the left endpoint and the smallest for the right. Intersect the four intervals. When the readings decrease monotonically with initial heat the extrema occur at the endpoints of its uncertainty interval. This gives an exact guarantee over the whole interval, even though the four readings share the same perturbation. A failed guarantee only establishes that some allowed setting changes at least one code.

The [threshold calculation](threshold_band.py) uses rational endpoints with no clipping after the threshold shift. Run `python -B reachable/test_threshold_band.py` to compare its guarantees with direct rounding on 12,544 small interval cases, including ties. These tests use no weather inputs. The equal-equilibria control sits on a rounding boundary in the ideal construction. For that control compare drifts in exact arithmetic and report floating-point discrepancies separately. Do not infer a nonzero physical response from a last-bit difference.
