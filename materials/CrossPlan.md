# Does the surface 101 exception follow the material or the sampled locations?

The [calibration](README.md) used a different set of 4,096 UV coordinates for each of four synthetic material phases. On the original diagonal, the quadratic correction gave a larger roughness-change error than the linear fit only on surface 101. The phase and the sampled coordinates varied together. This follow-up is retrospective. The original four comparisons are already known.

## Locked comparison before evaluating crossed cells

Use the archived calibration and unchanged evaluator. With NumPy default_rng(1947), take four successive draws of shape (4096, 2) in the original order and label them by their original surfaces 100–103. Evaluate every phase on each of those four draws, with unit mask, at frost 0.15 and 0.95. Use the same UVs for each method and both states within each cell. No training, new phases, fitted thresholds, extra draws or image selection.

For each point subtract low-frost roughness from high-frost roughness, then take the absolute difference from the reference change. Average across points for each method. Report all 16 quadratic minus linear errors and the four equally weighted row and column means. Positive favors linear. Call magnitudes at most 1e-10 ties. Require all eight diagonal method errors to match the seven-decimal archive within 5.01e-8 and check the difference via a second calculation that subtracts the reference at each state first. Require agreement within 1e-12. Stop on disagreement.

* **Phase pattern** requires all four entries for phase 101 positive and all other entries negative.
* **Location pattern** requires all four entries for the original draw 101 positive and all other entries negative.
* All other outcomes, including any tie, are mixed. Retain the full matrix regardless of outcome.

This is a finite sensitivity check of two fitted methods. Shared points and phases preclude interpreting the 16 cells as independent samples. No inference about a new ice process, perceptual quality or a measured surface follows.
