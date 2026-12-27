# Keeping the information in an unsupported reading

When the [neural likelihood](ActionSensor.md) rules out both candidates, the distances to their allowed readings can still differ. Keep every supported prediction fixed. For unsupported triples compare the prior, the nearest predicted triple and the nearest allowed box. Use squared Euclidean distance. For a box, subtract two from each absolute byte residual, floor each result at zero and sum the squares. Split ties equally. A fourth rule uses the privileged analytic posterior on unsupported triples only.

| Phase | Equal weights | Nearest center | Nearest box | Privileged |
|---|---:|---:|---:|---:|
| 142 | 4.9472% | 0.0887% | 0.0874% | 0.0681% |
| 251 | 4.7019% | 0.0954% | 0.0951% | 0.0768% |

These are classification errors over all readings. At phase 142, nearest box made 142 outright mistakes and tied 3,576 times among the 919,819 unsupported readings. Nearest center made 1,659 mistakes and tied 777 times. Counting half a mistake per tie leaves a much smaller difference than counting outright mistakes alone.

Nearest box also gave lower squared action error than nearest center in all 24 phase, action and channel comparisons. Each of the three alternate rules beat equal weights and the original neural likelihood with analytic effects in every comparison. None beat the analytic likelihood with neural effects. Even the privileged rule leaves supported neural decisions intact.

For the phase 142 addition example the roughness loss fell from 6.928 × 10⁻⁵ with equal weights to 1.295 × 10⁻⁶ with nearest box. The analytic observation model with neural effects gave 1.136 × 10⁻⁶. The default fallback accounted for much of the apparent penalty of using neural observations. Neither distance rule is a calibrated posterior. These synthetic results apply to the specified pair bank and bounded errors.

[Plan](ActionFallbackPlan.md) · [Decision rules](action_fallback.py) · [Independent projection check](test_action_fallback.py) · [Scores](action-fallback.txt)

Rule rows give correct, wrong and tied counts on unsupported readings and then conditional and total classification error. Loss rows list the four full losses in table order, then the four unsupported contributions. The first sign compares center with box. Each alternate rule is then compared with the prior, AN and NA in that order.

A [dependence test](ActionDependence.md) varies how the same marginal errors occur together.
