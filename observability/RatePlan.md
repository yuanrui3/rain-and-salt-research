# How much does a rate limit protect a missing material trace?

A [previous sensitivity check](TraceResults.md) found that one missing site history permitted either ranking of two material approximations. Identical frost inputs had to agree but almost identical inputs could produce opposite normals. This follow-up asks whether the ambiguity survives a bound on how fast the reference can change **with frost at one fixed site**.

The earlier losses, rankings and missing-trace results are known. This is an exploratory analysis of the same 512 synthetic training nights. Fix these rules, constants and invented controls before computing rate-limited outcomes. Reuse [the original comparison](TracePlan.md) in full, including the two-second normal result as primary, the 10-second check, secondary roughness, separate step sizes and channels, trace definition, error units and absolute tie tolerance 10⁻¹². Reproduce the complete and repeated-state results first. No new fits, surfaces, lamps or held-out data.

## Assumptions from the reference equation

The reference [synthetic material](../materials/ice.py) receives frost f in [0,1] at full coverage. Its output at zero frost is the up vector and roughness 0.09. Assume a single fixed phase, seed, UV and tangent frame per site. Group exact duplicate f values, with no binning. Different traces have separate unknown functions. There is no temporal rate assumption. A jump in frost may produce a jump in shading.

For roughness write r(f) = 0.09 + 0.42 f + u(f). Require u(0) = 0 and

    |u′(f)| ≤ 0.16 (0.90 + 1.224 f).

For the unit shading normal require n(0) = (0,0,1) and

    ‖n′(f)‖ ≤ 0.14 × 1.20 × (1.38 + 0.73 × 3.6 × 2/(3√3) f).

Derivatives are bounded almost everywhere for absolutely continuous functions. These are sufficient envelopes for the synthetic reference. To derive them, write t for the reference tanh ridge. Its derivative is 1.8(1 − t²). The roughness correction before multiplication by f has magnitude at most 0.68 + 0.22 and derivative at most 0.68 × 1.8. Its clipping is inactive and even the direct loose final range [0.09,0.654] is inside the shader clamp. The larger derivative class still gives increasing roughness in [0.09,0.75192] since the residual derivative stays below 0.42 in magnitude.

The unscaled slope is a sum of unit directions with absolute coefficients summing to at most 1.20. Its multiplier is at most 1.38. Differentiating the multiplier uses max |t|(1 − t²) = 2/(3√3). Component clipping cannot increase the Euclidean speed. Normalizing the resulting vector cannot increase speed either, since its third component is one before normalization. Integrating the bound gives total angular travel below 0.32 radians, so feasible paths stay in the upper hemisphere. No measured ice property or neural approximation guarantee is inferred.

## A one-dimensional transport calculation

For each site expand the squared-error difference using the [common reference coefficients](Hidden.md). Sort the observed inputs and insert f₀ = 0 with zero coefficient if missing. Let cⱼ be the summed coefficient at fⱼ, Sⱼ the sum of all cₖ with k ≥ j, and Bⱼ the integral of the derivative envelope over [fⱼ₋₁,fⱼ]. Write the unknown function as its anchor plus successive increments. The unknown part is now a sum of Sⱼ dotted with increment j. Thus its largest possible absolute contribution with Euclidean increments is

    Σⱼ Bⱼ ‖Sⱼ‖.

Include the anchor contribution and the known linear term for roughness separately. This is summation by parts, related to [Vallender’s line formula](https://doi.org/10.1137/1118101), [Ciosmak’s vector transport duality](https://doi.org/10.1007/s00526-021-02095-2) and our [exposure calculation](Exposure.md). We apply existing mathematics to incomplete registered traces. We do not claim a new transport result.

For scalar residuals, take each increment at its limit in the sign of the suffix coefficient, or zero when it vanishes. Interpolate in cumulative rate. Reversing all increments gives the other extreme. Both are attainable within the stated derivative class. They need not be realizations of the original material equation.

For normals the Euclidean calculation relaxes unit length. Intersect its outer interval with the earlier repeated-state interval at each site. To supply feasible inner witnesses for each direction, start at up and visit inputs in ascending order. Move along the shortest great-circle arc toward the signed suffix vector by the smaller of its angle and Bⱼ. Hold on zero coefficients. At antipodes project the least aligned coordinate axis onto the tangent plane, breaking ties x, y, z. Parameterize each arc by cumulative rate. Always include the original reference as a feasible choice. This construction need not attain the true extremum.

## Decisions and independent checks

Report the lower and upper differences with at most one missing trace. Use exact scalar endpoints. For normals give both the outer bounds and feasible witness endpoints. Count separately a certified unchanged strict preference, an attained tie, an attained reversal and an unresolved interval. An outer interval crossing zero alone never establishes a reversal. Give the first trace budget that permits loss of a strict preference under each bound, using the same sorting and recurrence as before. The relaxation yields a lower bound on this budget, a feasible construction yields an upper bound when it succeeds. Report unavailable if no such budget exists. Separate ties from strict reversals at the first crossing.

Check each original reference against the anchor, increment limits and repeated-state constraints. Use angular distance via chord length for normals. Check direct squared-loss differences at all claimed witness endpoints and first crossings including the predecessor. Verify the suffix identity by direct products, the scalar extrema by exhaustive signs on small inputs and feasibility of angular paths including an antipodal target. Check containment of the original values, exact grouped identities, nesting with the previous intervals and all-at-once ordering against a cardinality recurrence to 10⁻¹² absolute error. Stop on a failed check and preserve the failure. These are conditional bounds on the same synthetic comparisons. Neither a real-world error model nor a visual threshold is specified.

## Invented controls before the comparison

From the repository root run `python observability/test_rate.py` and `python observability/test_rate_site.py` with assertions enabled. The [integrated envelopes](rate.py) are checked against midpoint integration of the affine rates. The [first test](test_rate.py) compares scalar extrema with 3,888 directly scored vertices across 243 coefficient vectors. For 64 three-dimensional examples it constructs vectors attaining the relaxed bound and independently measures angular steps in the feasible paths using cross products. It also checks antipodes, a zero direction and the anchor alone.

The [site calculation](rate_site.py) groups repeated inputs, checks the measured trace against the assumed class and expands the proposed paths back into the original order. A [second test](test_rate_site.py) checks 40 cases with repeated states both with and without an explicit observation at zero. It compares 640 scalar path scores and tests rejection of inconsistent duplicate observations. These checks use invented values only.
