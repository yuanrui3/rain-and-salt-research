# Eight simultaneous lights cross the numerical threshold

A fixed mixture of eight of the [33 tested directions](PatchMixture.md) reversed the lighting drift ranking. The higher penalty gave mean squared drift 6.55516 × 10⁻¹² and the lower gave 7.67350 × 10⁻¹². Their difference was −1.11834 × 10⁻¹², only 1.18341 × 10⁻¹³ past the prespecified negative threshold. This small, deliberately selected difference is a counterexample to a uniform ranking. It does not predict a visible improvement.

| Light ID | 0 | 1 | 2 | 3 | 5 | 7 | 21 | 29 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Parts in 100,000,000 | 286 | 5,610 | 4,904 | 7,534 | 13,794 | 22,313 | 1,303,685 | 98,641,874 |

Light 29 alone takes over 98% of the weight. We held the mixture fixed across all storms, sites, histories and schedules. We used floating neural outputs and summed the lights before computing the weather contrast. Only the lighting changed.

## Finding and verifying a witness

We added 10⁻¹² to every entry of the earlier matrix Q, which shifts the quadratic form by that amount for weights summing to one. We divided each entry by the geometric mean of its two shifted diagonal entries. Starting from uniform weights, we took 3,000 steps subtracting 0.025 times the scaled matrix applied to the current weights and projecting onto the probability simplex. We divided the final coordinates by the square roots of the shifted diagonal entries and normalized again. Rounding to integer parts placed the residual on the last active light. This search need not find a global minimum.

A separate search of interior stationary candidates on triples gave a smallest value near −9.210 × 10⁻¹³ on lights 0, 7 and 30. This remained a tie under the original rule. We do not infer a minimum number of lights from that numerical search.

We evaluated the witness exactly as a rational expression in the computed binary64 entries of Q. A second calculation rebuilt the material and light responses independently. It converted the individual floating light responses to integers with a common power-of-two denominator before weighting, subtracting or squaring. Both checks crossed the same threshold and agreed within 10⁻¹⁸ in squared response units. This checks arithmetic after the respective floating inputs were formed. It does not bound deviations of either rendering model from measured light.

[Plan](PatchConePlan.md) · [Calculation](patch_cone.py) · [Independent check](test_patch_cone.py) · [Results](patch-cone.txt)

The matrix row gives the signed difference and distance beyond the negative tie threshold. The last rows report squared drift for the higher and lower penalties. A [separate exact search](PatchSupport.md) determines the minimum number of lights for this threshold.
