# Does a bound on drying error tell us anything about a material?

## Design before evaluating the frozen weights

The [single-clock calculation](ClockBound.md) bounds a scalar error. We want to know when that information constrains the change in roughness or normals more tightly than the entire allowed output range. This is a worst-case question about two evaluations of **one fixed function** at identical surface coordinates, phase and mask. It does not compare learned predictions to a physical reference.

Use [the existing synthetic material](../materials/ice.py) with its archived weights, continuous input and full mask. For this test only, moisture is passed in as the frost scalar f. The phase can be arbitrary for the bounds. No refitting or held-out data. Publish this design before evaluating the constants or the sampled contrasts.

## What is being bounded?

For each d in {1/1024, 1/64, 1/8, 1/2}, allow a log moisture error up to −log(1−d). Thus for positive inputs h ≥ l, one has l ≥ (1−d)h and h−l ≤ d. Include h=l=0 by continuity. Bound the absolute scalar roughness difference and Euclidean distance between unit tangent normals. Report every d, including cases in which a bound gives no information.

As a common benchmark, the implemented roughness expression ranges from 0.09 to 0.75 under the correction clamp. The range-only gap is 0.66. The two slopes before normalization each lie in [−0.21, 0.21]. Thus the unit normals lie within angle arctan(R) of the vertical with R²=2(0.21)². The maximum chord allowed by that cap is 2R/sqrt(1+R²). Both benchmarks ignore the trained weights and any additional constraints from the common coordinates.

## Analytic bounds

Clipping a scalar is nonexpansive. The map from a two-component slope x to normalize((x,1)) has derivative operator norm at most one along the line between any two slopes. Hence a slope difference also bounds the chord.

For the analytic material the unscaled ridge factor is tanh of an affine expression of slope 1.8 in f. Its magnitude is at most one. The absolute value of tanh times its own derivative in its argument is at most 2/(3√3), which is below 2/5. The four absolute band amplitudes sum to 1.2. A conservative correction norm bound for the two slopes is 1.2 × 1.38. A derivative norm bound is 1.2 × 1.46 × 1.8 × 2/5. The scalar roughness correction and derivative have bounds 0.90 and 0.68 × 1.8 respectively. For the product by f, add each correction bound to its derivative bound. Multiply the slope result by 0.14. Multiply the roughness result by 0.16 and add 0.42. Multiply both by d.

## Two neural bounds

At one raw correction output k the derivative in f is

    Σᵢⱼ Aᵢⱼ hᵢ gⱼ,    Aᵢⱼ = 2 W₁[last,i] W₂[i,j] W₃[j,k],

where both tanh derivative factors lie in [0,1]. Compare two upper bounds on its magnitude.

* **Absolute paths.** Sum the absolute entries of A.
* **Centered paths.** Substitute hᵢ=(1+uᵢ)/2 and gⱼ=(1+vⱼ)/2. The new factors lie in [−1,1]. Bound the four terms separately. Add the absolute total, the sum of absolute row sums, the sum of absolute column sums and the sum of absolute entries. Divide by four.

The centered bound cannot exceed the absolute one by the triangle inequality. Neither optimizes over feasible activations. For correction derivative bounds D₁,D₂,D₃, use 0.14 d times the Euclidean length of (1.5+D₁,1.5+D₂) for normals and d times (0.42+0.16(1.5+D₃)) for roughness. The 1.5 allowance covers the external product by f. Use exact rational arithmetic for binary weight values and for squared bounds. These are real-arithmetic statements about the formulas. They exclude rounding in deployed shaders.

[Zhang, Zhang and Hsieh (RecurJac)](https://arxiv.org/abs/1810.11783) study bounds on neural network Jacobians. Our comparison uses two elementary estimates specialized to a single varying input and two hidden layers. No claim of priority or superiority to general verification methods.

## Reporting and checks

For each function, bound, d and channel give the raw upper bound, its minimum with the range benchmark and whether it is **strictly** smaller than that benchmark. Decide using exact squares. Report how many of eight neural rows per method improve on range alone, and any switches in that decision between methods. A tie with the range is uninformative. A smaller upper bound still need not be close to attainable.

As a lower check only, use phase 0, the 16 ordered coordinates in the [bank test](ShorePlan.md), h=j/64 for j=0,…,64 and l=(1−d)h. Report the largest observed distance and the first maximizing (u,v,j) within 10⁻¹² in lexicographic order. These probes cover only one edge of the input region. They give no evidence of a continuous maximum. Use the independent scalar implementation at every probe. Stop on disagreement above 10⁻¹² in any component or distance, a bound violation above that tolerance, a nonzero equal-input contrast or a nonfinite value.

Check the two path bounds by independent row and column contractions, including the input factor 2. Exhaust all binary derivative choices on small invented matrices, including opposite signs, all-positive and zero. Check the two global range benchmarks on extreme clamped values. Compare both channels at a zero mask as a negative control. Do not retune the thresholds after scoring.
