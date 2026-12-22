# The order flag reduced average squared error in every fixed normal projection

The [primary test](DirectionalPlan.md) passed. Among the 121 two-second collisions, the smallest gain was 0.822 millionths with the analytic material and 0.810 millionths with the neural material. Even the least favourable common direction gave a positive gain. No group showed a reversal.

Each site contributes the error in the change of its normal from parking to idling. Project that vector onto one unit direction shared across sites and histories in local tangent coordinates. The difference in mean squared errors between the frost-only and order-aware forecasts is a quadratic form. Its smallest and largest eigenvalues give the extremes over all such directions. The trace measures the gain in mean squared vector distance.

All values below are multiplied by one million. Reference denotes analytic predictions. Targets are always analytic.

| Seconds | Material | Nights | Minimum | Middle | Maximum | Trace |
|---|---|---:|---:|---:|---:|---:|
| 2 | reference | 121 | 0.822 | 71.130 | 136.300 | 208.252 |
| 2 | reference | 391 | 1.189 | 158.597 | 357.986 | 517.772 |
| 2 | reference | 512 | 1.104 | 137.930 | 305.590 | 444.624 |
| 2 | neural | 121 | 0.810 | 70.515 | 136.323 | 207.648 |
| 2 | neural | 391 | 1.167 | 157.623 | 356.997 | 515.787 |
| 2 | neural | 512 | 1.084 | 137.040 | 304.840 | 442.965 |
| 10 | reference | 121 | 0.927 | 87.104 | 169.533 | 257.564 |
| 10 | reference | 391 | 1.161 | 155.961 | 351.393 | 508.514 |
| 10 | reference | 512 | 1.107 | 139.691 | 308.409 | 449.208 |
| 10 | neural | 121 | 0.914 | 86.467 | 169.624 | 257.005 |
| 10 | neural | 391 | 1.138 | 154.943 | 350.419 | 506.500 |
| 10 | neural | 512 | 1.087 | 138.763 | 307.688 | 447.537 |

The 391 other nights and 121 collisions form the full 512. Both replays reuse the same synthetic training pairs. The [calculation](directional.py) checks every eigenvalue by projecting the original responses and reproduces the archived neural mean distances. See the [unscaled spectra](directional.txt).

This result allows individual nights or sites to get worse. A fixed local direction also differs from a world-space light shining across a curved object. Shadows, clamping, and visible image differences were outside the test.
