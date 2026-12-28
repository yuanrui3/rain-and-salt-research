# When does state stability determine material stability?

A perfectly stable difference can move after shading. Even a material that preserves **every zero** can reverse a ranking between two positive drifts. The stronger guarantee requires preserving lengths up to a fixed scale.

## What is being compared?

Write x and y for the early dry-first and wet-first states and x′ and y′ for their late counterparts. Keep one fixed output map D for the dry branch and one W for the wet branch. Each map returns the stacked values at the registered sites. Incorporate fixed site weights by multiplying each site by the square root of its weight. For a single comparison use Euclidean lengths of

    input change    d = (y′ − y) − (x′ − x)
    output change   h = W(y′) − W(y) − D(x′) + D(x).

The maps can have different coverage masks, but each stays fixed across schedules. Compare two possible late pairs with the same early pair. This isolates order preservation by the material. Neither state accuracy nor a viewer's ability to see a difference is part of this question.

## A guarantee for unrestricted inputs

Let all four states range freely over the same convex subset of a finite-dimensional Euclidean space with at least two points. Work in its affine span. Assume both output maps are continuous.

**Zero preservation.** Every d = 0 implies h = 0 exactly when W and D are affine with the same linear part A. Their constant offsets may differ.

**Strict ranking.** Every strictly smaller input length gives a strictly smaller output length exactly when the zero-preservation condition holds and AᵀA = c²I for some c > 0. This is a scaled isometry into the stacked output space.

Here is a proof.

1. Under strict ranking, equal positive input lengths must give equal output lengths. Shrink one candidate's two late states toward the early states by the same factor. The input length decreases strictly. Take the limit by continuity, then exchange candidates. At zero length, perturb one late state toward any distinct point in the domain. This gives positive input lengths tending to zero. Every zero-length candidate must have output length at most that of the limiting candidate. In particular choose the unchanged pair as the limit. Its output change is zero.
2. For zero preservation set x = y and x′ = y′. Then W − D is constant. A common map remains after subtracting this constant. On any segment, take the two consecutive half steps as the dry and wet shifts. The midpoint output must be the mean of the endpoint outputs. Repeated bisection and continuity give affinity on the segment, as in the [single-map argument](../penalties/Curvature.md). Conversely, a shared linear part gives h = Ad.
3. At a relative interior point hold the dry state fixed and move the wet state a small common distance in arbitrary unit directions. The tie argument forces ‖Au‖ to be constant on the unit sphere. Strict ranking against zero makes this constant positive. Squaring and using polarization gives AᵀA = c²I. Conversely ‖h‖ = c‖d‖ preserves the ranking.

The distinction matters already for the linear map (u,v) ↦ (3u,v). The vectors (1,0) and (0,2) have lengths 1 and 2 and map to lengths 3 and 2. Unequal coverage can break even zero preservation. Let W(z) = z/2 and D(z) = z. A shared step of one gives output drift of magnitude 1/2. Wet and dry steps of two and one give output drift zero.

## Pooling and normals

With several independent contexts, let pⱼ and qⱼ be positive weights in the input and output sums of squared lengths. For a universal pooled ranking each context needs a common branch linear part Aⱼ and **the same c across contexts** in

    qⱼ Aⱼᵀ Aⱼ = c² pⱼ I.

Apply the argument to the product domain with input and output coordinates rescaled by their square root weights. A context with positive input weight and a permanently closed output gate cannot meet this condition. If only a restricted set of joint states is attainable, the product-domain necessity need not hold.

An affine vector confined to the unit sphere is constant on a segment. Indeed the midpoint of two distinct unit vectors has length strictly below one. Thus a changing unit normal at a positively weighted site rules out universal zero preservation on this continuous domain. The same midpoint obstruction applies to three equally spaced samples with distinct endpoint normals if zero preservation is demanded on that grid. It does not give the size of a reversal.

## What happens on the actual frost-code grid?

We probed a [fixed material interface](../shelter/check.py) at phase 100 and full coverage. The grid includes codes 0–217. Each comparison uses the same early codes i and i+k. In A both branches advance by k. In B only wet advances by one. In C dry advances by k and wet by k−1. Input contrast drift is zero in A and one code in either alternative. A strict reversal means A has **larger** RMS output drift by more than 10⁻¹².

| Material | Channel | A versus B | A versus C |
|---|---|---:|---:|
| Analytic | Normal | 9,393 | 0 |
| Analytic | Roughness | 7,267 | 7,873 |
| Neural | Normal | 9,365 | 51 |
| Neural | Roughness | 7,253 | 7,850 |

Each cell counts reversals in 11,772 constructed comparisons. None tied. In C the two candidates differ in just one late code. For neural normals the largest gap there was 5.653 × 10⁻⁶ at k = 43, i = 0. A moved from (0, 43) to (43, 86), while C ended at (43, 85). The analytic normals showed **no** reversal against C. The theorem does not require every family of probes to produce one.

The [plan](DriftOrderPlan.md), [full results](drift-order.txt) and [independent evaluation](test_drift_order.py) separate this grid from the [164 inspected weather pairs](ShortPaper.md). Code combinations are freely chosen. We have not shown that a single weather trajectory visits these states. The counts are neither probabilities nor a material accuracy comparison.
