# Do smaller errors on neighbouring keys carry over to a weather-by-action contrast?

The [block comparison](Results.md) found that the anchored basis estimated changes between adjacent keys more accurately than the full control, despite larger errors between keys. A player action can compare four widely separated states instead. Test this transfer before claiming any benefit for a time skip.

This is a follow-up prompted by an observed secondary result. It reuses both the eight synthetic tiles and previously inspected training nights. It is a sensitivity analysis, with no new holdouts, model selection, fit or claim about a player's perception.

## Freeze before joining the inputs

Take the 512 synthetic training nights from the [trace study](../observability/TracePlan.md) in their original two-by-two branch order. Read the exact frost fields from the same replay input function as the [trace implementation](../observability/trace_sensitivity.py). Primary time step 2 s, separate sensitivity check at 10 s. Cross every night with all eight phases in the [codec protocol](Plan.md). Sample 64 texels at the Cartesian product of indices 8 + 16j for j from 0 to 7 on each axis, at coordinates (index + 0.5)/128. Do not reuse the original trace study's material targets at different sites. Use coverage 1 and evaluate the synthetic equation directly at the exact frost value, site and phase of every endpoint.

For each phase use [the same serialized payloads](storage.py) and all five methods, without refitting. Reconstruct unprojected X, Y and roughness at the sixteen key indices. At intermediate frost linearly interpolate these three channels and only then recover Z and normalize and clamp as in the [original scorer](measure.py). Count repairs over the four endpoints. Check equivalence to direct coefficient interpolation on test inputs. Add the uncompressed 16-key XY and roughness interpolant as a diagnostic for interpolation alone. Do not describe it as equal cost.

## Test and report

At a site, let e be the four predicted minus reference material errors, with separate analyses for the three-component normal and scalar roughness. Use signs (−1,+1,+1,−1). For each phase, method and time step compute the following three means over all 512 × 64 night-site pairs. Keep identical inputs and zero interactions in the denominator.

1. Endpoint loss E is the mean of the four squared error norms.
2. Interaction loss I is the squared norm of the signed sum of errors, averaged after differencing.
3. The cross term C is twice the sum over six distinct unordered pairs of endpoint errors of their dot product times the product of their signs, averaged over the same observations.

Verify I = 4E + C against differences of action effects computed directly from predicted and reference surfaces. Check that 0 ≤ I ≤ 16E. For two methods also verify the decomposition of the difference of I. Report all three statistics per phase and their equal-weight means. A negative C records net cancellation. It does not identify why two errors are correlated.

The upper bound follows from Cauchy–Schwarz. For the four signs s, the squared norm of the signed sum is at most (Σ s²)(Σ ‖e‖²), or 16 times the mean endpoint loss. A constant error across all four endpoints gives zero interaction loss. Errors equal to the signs times a common vector attain 16E. These are algebraic examples and need not obey the surface equation.

For the primary comparison report ΔE, ΔI and ΔC as anchored basis minus full control. If ΔE is positive, a lower interaction error requires ΔC < −4ΔE. Keep these values in the original squared units. Evaluate the reversal rule on the losses before formatting or rounding.

The primary test compares the anchored basis with the full sixteen-map control for normals at 2 s. A reversal requires strictly higher mean E but strictly lower mean I for the anchored basis. Both inequalities must hold for at least seven of the same eight phases and for the pooled means. Count differences within 10⁻¹² of zero as ties before scaling. A tie does not support a reversal. Report component failures. The 10 s replay, roughness and other methods are secondary and cannot rescue a failed primary test. Do not infer independent replication across phases or nights.

## Independent checks

Before computing the new outcomes, test a shared additive error, an error with the interaction signs, an error confined to one branch, a reversal of branch order and a zero error. Verify the identity by summing six dot products and separately by contrasting the endpoints. Include a reader that interpolates the coefficients before combining basis maps, checks registration, and rejects missing or reordered payloads. Publish this plan before running the comparison.

The [loss code](branch_loss.py) and [toy tests](test_contrast.py) can be checked with `python texture/test_contrast.py`. Preserve each original wet-first and cold-first action pair in order. Verify all comparisons against an alternative reader and loss calculation with absolute tolerance 10⁻¹² in the original units. Check the phase, ordered method labels, payload bytes and site coordinates before comparing responses. A failed check withholds the affected conclusion. Validation metadata do not enter the decoder or the byte comparison.
