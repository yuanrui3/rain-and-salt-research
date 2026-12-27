# How slowly can the repeated taper approach its limiting byte?

At the widest taper the [incorrect product](PatchLimit.md) still missed its limiting byte by up to 49 levels after 983,040 calls per hour. On this grid it takes **over 41 million calls per hour** for every pair to round to the limiting result. This is a bound on a mathematical sequence. Refining the incorrect update cannot recover the intended law.

| Width (mm) | Necessary calls per hour | Sufficient calls per hour | First success in doubling series | Misses at previous doubling |
|---|---:|---:|---:|---:|
| 0.001 | 13,187,094 | 13,251,349 | 15,728,640 | 63 |
| 0.005 | 2,632,738 | 2,645,558 | 3,932,160 | 57 |
| 0.020 | 41,148,442 | 41,161,213 | 62,914,560 | 33 |

## The slow cases are close to the top

Let d be the minimum depth, h the width and t = d/h. Only 0 < t < 1 needs checking. The warming and cooling speeds are v and 2. For n calls in each hour, write L for minus the logarithm of the product of taper factors. The factor at each call uses the smaller endpoint depth. Looking outward from the minimum on each side, those log losses are left samples of the decreasing function F(u) = −log(u²(3−2u)) for u ≤ 1, extended by zero above one. Define

    I(t) = ∫ from t to 1 of F(u) du
         = 3(1−t) + 2t log t − (3−2t) log(3−2t)/2
    B = h (1/v + 1/2) I(t).

The integral lies between the left and right sums. Their difference on each side after rescaling is F(t), so **nB ≤ L ≤ nB + 2F(t)**. For this aligned event, increasing n moves each fixed sample index closer to the minimum and can only add nonnegative terms. Thus L never decreases, even between nonnested resolutions.

With surviving amplitude A the byte becomes zero exactly when L > log(2A). Substitute the upper and lower bounds in turn and take the maximum required integer count over pairs. The check visits only ambiguous cases directly. At each width the pair maximizing both bounds has depth index 64 and query index 62, 56 or 32 respectively, counting from zero.

As δ = 1−t tends to zero, F(1−δ) = 3δ² + O(δ³) and I(1−δ) = δ³ + O(δ⁴). At fixed speeds and width the required count therefore grows as the inverse cube of the fractional distance from the top. The discrete grid places points differently relative to each width. Width alone does not order the observed counts. A [rendered comparison](PatchBiasPath.md) separates changes in the law, implementation and material.

[Plan](PatchRatePlan.md) · [Calculation](patch_rate.py) · [Independent check](test_patch_rate.py) · [Results](patch-rate.txt)

The independent check integrates by a high-precision series, checks quadrature, replays the earlier resolutions directly, and tests one call below the necessary count and at the sufficient count on the hardest pair. Rows give width, each bound with depth and query indices, then the preceding and first successful doubling with counts of misses and ambiguous cases.
