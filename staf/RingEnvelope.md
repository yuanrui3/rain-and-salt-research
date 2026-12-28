# Keeping the signs narrows the collision interval

With unknown gain and independent bounded relative errors, the first possible collision of all five readings between the [two roughness bands](RingBands.md) now lies between **4.63415% and 4.77778%**. The previous lower bound was 4.22054%. This improvement comes from keeping opposite lamps separate. The upper bound still uses the [same diagonal pair](RingTilt.md).

## A necessary condition

Normalize each ring reading by its own site's vertical signal. Let A and B be the resulting four-vectors for the smoother and rougher sites. The full five-vector of componentwise ratios, scaled by its vertical ratio, consists of Aᵢ/Bᵢ and one. Its maximum is at least one. If any component is at most c < 1, the [gain interval test](RingTilt.md) requires

    e ≥ (1 − √c)/(1 + √c).

For the smoother exponent p ≥ 16 the [previous slab bounds](ring-bands.txt) already give a cap on at least one ratio. The ratio of the normalized ring sums is a positive weighted average of the component ratios, bounded above by the largest applicable slab bound divided by 0.705. Below we handle the remaining exponents.

## Restricting the search

Use the axis with the larger absolute slope at the smoother site and reflect it to give a nonnegative slope s there. Let t be the absolute slope on that axis at the rougher site. Its sign is unknown. Both magnitudes are below 0.101. For signed slope u the normalized lamp value is

    (0.8 + 0.6u) (0.3 + 0.5 k w^p)/(0.3 + 0.5 k),
    w = (3 + u)/√10,     k = z^p.

This increases with u at fixed k and p, and decreases with k. At fixed z and u it decreases with p throughout [9/8,16]. To see this, the derivative has the sign of

    (0.3 + 0.5 k) w^p log(w) + 0.3 log(z) (w^p − 1).

Here 0.916 < w < 0.982. The magnitude of the negative term is at least 0.3 times (1 − w) w¹⁶. This latter product without the 0.3 exceeds 0.01 since its minimum on the closed interval occurs at an endpoint. The opposing term is below 0.3 × 0.006 as in the [scalar proof](RingGap.md).

Thus use p = 10.5 for a smoother upper bound and p = 32/9 for a rougher lower bound. In a slope bin [a,b] the smoother z² is at least max(0.99, 1/(1 + 2b²)), because the other slope is no larger. The rougher z² is at most 1/(1 + a²), allowing the other slope to vanish. Apply these bounds to k and use the appropriate endpoint for each signed u.

For each bin pair and both relative orientations, take the smaller of the two opposing ratio upper bounds. Then take the maximum over all cells and the earlier high-exponent cap. This covers the continuous disk, including both choices at a tie. Many allowed combinations of interval endpoints need not be realizable.

| Bins per axis | Upper bound on a component ratio, rounded up | Certified error floor, rounded down |
|---:|---:|---:|
| 32 | 0.834979 | 4.50569% |
| 128 | 0.831401 | 4.61281% |
| 512 | 0.830690 | 4.63415% |

The [code](ring_envelope.py) encloses powers by rational comparisons, rounds normalized signals outward at 10⁻¹⁵ and compares ratios by integer products. It also checks feasible bin centers against the original shader at extremal orthogonal slopes and exponent endpoints. This calculation does not assume equal tilt or measured camera noise. It leaves a gap in the full-vector threshold.

[Plan](RingEnvelopePlan.md) · [Output](ring-envelope.txt)

[Both slope coordinates](RingBox.md) narrow the remaining interval by retaining the shared height at each site.
