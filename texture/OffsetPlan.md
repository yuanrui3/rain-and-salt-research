# Does the choice of block corner matter for an action comparison?

Every probe in the [defrost replay](InteractionResults.md) had coordinates 8 + 16j in both axes. That is the first texel of a 4 × 4 compression block. The earlier result is conditional on this sampling grid. This follow-up is prompted by that observation and uses no new nights, phases or fitted materials. Keep the earlier five-of-eight decision unchanged.

## Separate sampling from block alignment

Use the same two-second normal replay only. Keep the anchored basis, the full sixteen-map control and the uncompressed diagnostic. Preserve the original phases, inputs, projection, all four branches, normalization, E, I and C, and the [signed loss tests](InteractionPlan.md). For each (u,v) in {0,1,2,3}² run two comparisons.

1. **Fixed sites.** Change the block origin, placing each original probe at local column u and row v. The containing block begins at (x−u,y−v). Keep the physical texel, target and weather exactly fixed. Preserve the same global map scales, bases and coefficients. Change only the 4 × 4 neighbourhood presented to the block encoder. The probes are interior, so no sampled block needs a boundary convention.
2. **Fixed blocks.** Keep the original compressed maps and move every probe to (x+u,y+v) within its original block. Recompute the reference at those sites. This is a separate sampling test because the physical location also changes.

Report each phase and the pooled ΔE, ΔI and ΔC for each offset along with the original reversal counts and decisions. Give equal weight to offsets. Each phase contributes one averaged triple per method. Also report the minimum and maximum counts over offsets and the number of positive decisions. Treat these as a sensitivity grid, never as independent replications. Do not choose the best offset.

## Primary question and checks

Does the original failure of the joint reversal rule at (0,0) hold for every fixed-site block origin? Call the binary decision sensitive to alignment if any origin changes it. Give the equally weighted decision separately. A stable decision alone does not imply stable effect magnitudes. The fixed-block experiment cannot establish a codec effect in isolation.

For each offset keep the initial rule. A tile counts if ΔE > 10⁻¹² and ΔI < −10⁻¹². Require both inequalities for the equal-weight mean over tiles and for at least seven tiles. For the decision averaged over offsets, average each tile's three losses over all sixteen offsets before applying the same rule. Use the original squared units throughout. The fixed-block analysis and offset-averaged decision are secondary.

Verify (0,0) against the published replay for all methods. The uncompressed values must be invariant for fixed sites. Compare sampled-block encoding against a direct full-map shift and inverse shift using identical basis maps. Never recompute a basis on a rearranged array. Check both approaches on toy arrays with distinct axis values, including all sixteen positions and weight accounting. Require absolute agreement to 10⁻¹² in original units. Withhold conclusions on failed registration or numeric checks. Publish the protocol before new scores.

Run `python texture/test_origins.py` for [the registration tests](test_origins.py). The [reader](origins.py) compares coding only the sampled blocks with a full-map cyclic shift, coding and inverse shift. No sampled block crosses a wrapped boundary. The same float32 channel limits and binary16 weights apply at every origin. The test also compares moving the probes against directly indexing the original serialized reconstruction.
