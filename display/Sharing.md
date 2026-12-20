# How widely must the choice of light be shared?

The [balanced test](Order.md) preserved the forecast advantage. The [local test](Local.md) found a possible reversal in every comparison. These results are known. The second design changed light frequencies, the number of frames and the scope of the choice together. This follow-up separates the scope of the choice from cancellation inside a blend.

## Fixed questions

Use the same synthetic training nights, two replay steps, 64 probes per night, light groups, 24 ordered comparisons and signed gap convention as in the [local protocol](Mixtures.md). Do not change the forecast, shading, controls, labels or numerical guard of 10⁻¹⁰. A single choice always applies to the two methods, reference, actions and weather orders. Study the following nested scopes.

| Scope | Shared over | Choices per comparison |
|---|---|---:|
| Global | All nights and sites | 1 |
| Night | All sites within one night | 512 |
| Site | One site on one night | 32,768 |

For each scope compute the exact range of **mean gaps for pure lights**. A pure choice uses one light with no blending. Use unrestricted frequencies, including the possibility that all nights use the same direction. Then ask whether the ranking holds for **arbitrary convex mixtures** at global and night scope. Site mixture extrema were already measured. A selection using the observed errors is an adversarial diagnostic. It is unavailable to a player or renderer.

## Calculation

For signed errors a and b after the weather-by-defrost contrast, form dᵢⱼ = |aᵢⱼ| − |bᵢⱼ| for site-night i and light j. Within each scope block average d over its observations, take the smallest and largest entries over lights, then average those extrema over blocks. This gives the pure interval because blocks are equal sized. Reconstruct and directly evaluate both winning assignments using the first index in case of an exact tie. All three intervals must be nested and contained in the prior site mixture interval.

For a mixture p shared across one block, let sᵢ be the sign of the unweighted sum over lights of bᵢⱼ, with zero mapped to zero. For each observation,

    |Σⱼ pⱼ aᵢⱼ| − |Σⱼ pⱼ bᵢⱼ| ≤ Σⱼ pⱼ (|aᵢⱼ| − sᵢ bᵢⱼ).

This follows from the triangle inequality and |x| ≥ sx for |s| ≤ 1. Average the right side over observations in each block and take its maximum over lights. Average the block maxima for a sufficient upper bound. Negate the result with methods exchanged for the lower bound. Use this single choice of signs. Do not optimize signs after observing outcomes. These bounds may extend beyond the attainable range. Require them to contain the pure interval and require the global outer interval to lie inside the night outer interval.

## Interpretation fixed before scoring

For each of 24 cells report the raw gap, all three pure intervals, both mixture outer intervals and a decision for each. Preserve a raw tie within the guard separately. A pure reversal requires a strict sign opposite to the raw ranking beyond the guard. A pure interval entirely beyond the guard on the original side is stable. For mixtures, classify a reversal only on a pure witness in the corresponding scope and claim stability only if the outer interval stays strictly on the original side beyond the guard. Otherwise report unresolved. Retain all unresolved cases. The test gives no reversal frequency and cannot isolate an engine implementation.

Reproduce the same 36 aggregated instantaneous interaction scores and all 24 raw gaps. Independently validate the bounds by expressing the upper slack over the pure gap as twice the absolute second-method error with sign opposed to the chosen sign, or once its magnitude at zero sign. Test exact small fixtures for a scope-dependent reversal, a reversal requiring a mixture and a loose bound without a reversal. Require agreement within 10⁻¹⁰ or stop interpretation. Keep the final groups untouched.
