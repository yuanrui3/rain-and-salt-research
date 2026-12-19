# Where does the direction of drift change?

[Earlier evidence](Concentration.md) shows lower pooled thickness drift and higher material drift with a larger interaction weight. Removing one pair reversed both continuous material increases. Before examining intermediate drift values, fix this retrospective diagnostic. Its purpose is to distinguish a change already present at the material input from one that first appears after evaluating the neural material.

## Scope and stages

Reuse the fixed [primary comparison](Plan.md) on all 164 inspected training pairs and the original [precision settings](Packing.md). Compare both minus main. Report the same summaries separately on the 163 pairs left after omitting zero-based pair 30 from scoring, solely because the previous analysis identified it. No other exclusions, parameter changes, outcome selection or new groups. Use the existing ten-second reference masks and all 16 sites including closed ones. Retain the original decision.

Use the following stages of the [released evaluator](../materials/ice.py). At each stage form the late minus early drift in the wet-first minus dry-first response, then its RMS across pairs and sites. Sum squared vector components before averaging. Report both arm values, difference and direction using the 10⁻⁹ absolute RMS tie tolerance. Compare directions within each stage. Magnitudes across stages have different units.

1. Ice thickness and rime fraction separately, then continuous frost f = 0.85 × rime × smoothstep(thickness / 1.6 mm).
2. For each representation x (f and nearest-byte f divided back to unit scale), record x and the product g of x with the reference coverage. Before coverage, x is a diagnostic input and can be nonzero where the output is closed.
3. Roughness with only the base term 0.09 + 0.42g, the learned term 0.16g c₃ alone, and their sum. Here c denotes the network correction clipped componentwise to [−1.5, 1.5]. The sum lies in [0.09, 0.75] because g is in [0,1] and the coefficient of g lies in [0.18, 0.66]. The final roughness clamp therefore cannot change it.
4. The tangent vector (0.14g c₁, 0.14g c₂, 1) before normalization and the final unit normal. Recover the former independently by dividing the unit normal by its positive third component.

## Checks and interpretation

For roughness verify that total mean squared drift equals the base and learned mean squares plus twice the mean product of their signed drifts. Print all three contributions and their differences between arms. Require closure within 10⁻¹⁴. Verify material outputs against direct evaluation and the pre-normalization reconstruction within 10⁻¹². Check byte inputs against the observed calls and all pooled and omitted final RMS values against independent replay of the [pair energies](influence.py) within 10⁻¹². Check the base roughness RMS against 0.42 times the gated signal RMS. Report failed checks before revising.

If gated frost drift rises, a larger drift already exists before learned detail. If base and full roughness differ in direction, identify the role of the learned term and its cross term. Compare the vector directions of change in RMS before and after normalization. Inspect both signs and ties without assuming monotonicity along the pipeline. No causal attribution to training, perceptual inference or generalization beyond the existing cases.
