# An exact scalar bound without scanning four billion tuples

The [quantized contrast bound](Quantized.md) maximizes a squared output change divided by the weighted input cost of reaching four codes. With one byte per cell, direct enumeration considers 256⁴ tuples at each site. For a scalar channel such as roughness, four upper envelopes suffice for each of two signs.

## Separate the choices

Write z for the sum of signed changes from the direct outputs and c for the sum of weighted squared distances to the chosen code intervals. For c positive, completing the square gives

    z²/c = max over real t of (2tz − t²c).

This uses the [quadratic transform discussed by Shen and Yu, equation 2.5](https://www.comm.utoronto.ca/~weiyu/2024_ICBS_KaimingShen_WeiYu_final.pdf#page=4), with signed z and unrestricted t. If a zero-distance code changes one output, choosing it alone gives an infinite supremum. Otherwise all zero-cost tuples have zero change and we assign them ratio zero.

Fix the sign σ of t and let r = |t| > 0. Divide the objective by r. Each cell can now choose its code independently to maximize a line in r,

    2σ sᵢ [Fᵢ(k) − Fᵢ(q(xᵢ))] − r wᵢ d(xᵢ,k)².

The four signs sᵢ are (−1,+1,+1,−1). The decoder and input anchor for a given history stay fixed across schedules. For each cell sort the lines by slope, retain the greatest intercept for each slope, and keep a stack of active lines. Pop the last line if its intersection with the new one is no later than its own start. The new line dominates it from that start onward. This construction uses full lines on a common half-line. [Hershberger’s segment algorithm](https://www.sciencedirect.com/science/article/pii/0020019089901361) addresses the more general case of differing domains.

## Why one tuple per interval works

Between consecutive changes of the active lines, take the four selected codes and evaluate their ratio z²/c directly. Every candidate is feasible in the code enumeration, so this cannot overestimate the maximum. Conversely, a positive optimum has t = z/c for some optimal tuple. At that t the four active lines maximize the transformed objective. At a breakpoint the neighboring selections also attain it by continuity. Their own ratios are at least that objective and therefore optimal. The zero optimum is covered by initializing the answer to zero.

For M codes per cell, each line enters the stack once and leaves at most once. Sorting the lines and the combined list of changes costs O(M log M) arithmetic operations with O(M) storage. Exact rational arithmetic also incurs bit costs. The calculation assumes independent inputs and scalar outputs. It gives no runtime claim for a renderer or corresponding complexity result for joint normal vectors.

In the [frozen comparison](MaterialBoundPlan.md), the separate factor exceeded the exact factor by at least 25% in [all 48 finite positive neural cases](MaterialBoundResults.md). The median ratio was 1.416012. The analytic and base controls also passed in every finite case. Half the cases for each method had infinite factors. The finite result alone gives little evidence for a neural effect.

### Why the linear control already gives a ratio near 1.414

Consider an ideal affine ramp with unit slope. A nonzero constant slope just scales both factors by its magnitude. The three finite anchors have fractional byte coordinates 0.25 or 0.75. Each cell can change by one code for an input distance approaching 0.25 code units. A change by d ≥ 1 codes needs at least d − 0.75 ≥ d/4. The separate squared factor is therefore 4 × 4² / (1/4) = 256.

Within one history both schedules start at the same anchor. To separate their outputs by one code requires a sum of squared distances of at least 1/16. For a separation d ≥ 2 the two input distances sum to at least d − 1, giving a squared cost of at least (d − 1)²/2 ≥ d²/16. For separations d and e across the two histories the squared contrast is at most (d + e)² ≤ 2(d² + e²). With weights 1/4 this bounds the squared factor by 128. Moving one schedule per history across its nearest threshold with signs chosen to add attains that supremum. The ideal ratio is √2. The [test](test_material_bound.py) checks the exact rational ramp separately from the rounded base decoder.

For finite absolute tolerances, the [range calculation](Radius.md) covers both independent errors and a common offset within each schedule.

## Checks

Run `python scope/test_scalar_bound.py`. It compares [the envelope implementation](scalar_bound.py) with independent exhaustive enumeration on 96 invented instances. It also tests simultaneous intersections, duplicate slopes and zero-cost jumps.

For the byte ramp F(k) = k/255 with equal weights and both anchors at 128/255, the exact squared factor is **64**. Each individual output change is at most twice the input change, so the four-cell bound is at most 64. Choose the adjacent code in the direction of each contrast sign. The output contrast changes by 4/255 while the input RMS approaches 1/510. The ratio approaches eight, attaining the upper bound as a supremum.
