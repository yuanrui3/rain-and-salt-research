# Can a comparison of surface codes survive partial registration?

This is a retrospective question about [published compression results](Results.md). We have seen the registered results and [a constructed ambiguity](Offsets.md). Freeze the analysis below before computing new ranges. Do not tune any code, change the primary comparison, search for views or reopen training or evaluation groups.

## Evidence retained

Keep the exact stamp replay, original three materials, nine times, incoming and outgoing assignments, true branch support at encoding and three fixed 214-byte reconstructions. Give an evaluator the two decoded slope-change fields at their proper sites. Supply only a **multiset of reference slope changes** within each tile for each edge component separately. A reference value already represents the stamp-minus-omission contrast at one site. Zero values stay in the multiset. Tile membership is fixed from the coordinates of the original site supplying that edge, including the one-site shift for incoming assignments. Anchor square tiles at (0,0) on the full 17 by 13 grid. Clip the final tiles and omit only the original missing border components.

The primary condition uses side length two at twelve seconds, analytic response, outgoing edges. Keep the incoming assignment as a required sensitivity check. Always report eight seconds, other times and other materials separately. Use side lengths 1, 2, 4, 8 and 17. One restores the registered score. Seventeen pools each component over the patch. Powers of two produce nested partitions, while the final step also absorbs the last strip. Never pool east and north values.

## Question

For each of Split minus Direct, Split minus Cosine and Cosine minus Direct report the registered difference in mean squared slope errors over all 412 edges and the sharp minimum and maximum if only these marginal reference records survive. Require **one common placement** of the reference for both codes in each comparison. Compare with separately matching each code to its own best permutation. The latter is a comparison of distributions and cannot certify the registered order.

Expand the difference before optimizing. Its only placement-dependent term is minus twice the dot product between the placed reference and the difference of predictions. Each tile and axis can be sorted in matching or opposite order to attain the endpoints. The swap of two inverted values proves optimality. The admissible assignments describe the available marginal information alone. They need not correspond to a coherent displacement, an integrable field, a physically possible material, or a reference that would reproduce the two bit streams if re-encoded. No physical reversal claim follows.

Use 10⁻¹⁵ squared slope units for numerical ties. Call a direction certified only if the entire interval lies beyond that tolerance on one side. Report ties that are forced, intervals allowing either strict ordering, and remaining cases separately. Preserve zero controls. The current tolerance classifies the new squared metric only. Recheck the previous RMS decisions with their original tolerance. No statistical inference over times or engine performance claim.

## Independent checks before interpretation

Enumerate every permutation on small invented tiles including equal values, both axis signs and cases where independent matches give different reference placements. Construct both endpoint witnesses and recompute their differences from residuals. Verify original site indices at both borders and all 412 entries exactly once, singleton agreement, all registered scores against the archive, interval nesting and equal predictions. Check the printed primary table and every decision against an independent implementation. Retain undecidable outcomes.
