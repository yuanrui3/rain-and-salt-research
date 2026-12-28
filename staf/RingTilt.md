# Tilting both normals makes a five-reading collision easier

With both normals tilted along the same diagonal, the five readings at roughness 0.4 and 0.6 can coincide with a relative error allowance of **4.77778%**. The [flat example](RingGap.md) required 4.88910%. This improvement uses unequal tilts.

## How to compare two fixed vectors

Let a and b be the two vectors of positive readings before applying gains. Divide out the first gain. Write m and M for the minimum and maximum of the five componentwise ratios aᵢ/bᵢ. A common relative error allowance e below one permits the second gain g precisely when

    M/F ≤ g ≤ m F,     F = (1 + e)/(1 − e).

Indeed, for each component the two intervals of possible readings must intersect. No component places any restriction on errors applied to another. At the smallest feasible e, F = √(M/m) and g = √(m M). One choice of opposite fractional adjustments to the two readings is δᵢ and −δᵢ, with δᵢ = (g bᵢ − aᵢ)/(g bᵢ + aᵢ).

## Four constructed pairs

For each rougher tilt, choose the smoother tilt to match the ratio of the positive and negative lamps. Since both normals have equal x and y, all four ring ratios aᵢ/bᵢ are then equal. The vertical reading provides the other constraint.

| Rougher tilt length | Smoother tilt length | Rougher gain | Error allowance |
|---:|---:|---:|---:|
| 0.025 | 0.01459835 | 0.90708307 | 4.882245% |
| 0.050 | 0.02923302 | 0.90800218 | 4.861596% |
| 0.075 | 0.04394108 | 0.90952488 | 4.826912% |
| 0.100 | 0.05876109 | 0.91163679 | 4.777776% |

All four thresholds are strictly below the flat threshold. The tilt lengths are tangent magnitudes. The smoother gain is one. The [calculation](ring_tilt.py) encloses each tilt by rational bisection with width below 10⁻¹⁶ and each threshold within 10⁻¹². It checks the four original shader readings and a separate vertical response at the unrounded estimates.

Combining the previous scalar lower bound and this construction leaves the first possible full-vector collision between approximately **4.22054% and 4.77778%**. We tested only four diagonal pairs. This does not identify an optimal pair or a physical noise level.

[Plan](RingTiltPlan.md) · [Results](ring-tilt.txt)

[Opposite lamp signs](RingEnvelope.md) improve the lower bound without restricting tilt direction.
