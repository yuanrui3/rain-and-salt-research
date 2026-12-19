# One threshold for four readings

Consider two invented records. In each, subtract dry-first from wet-first and then subtract the early result from the late one. Inputs are expressed in code units.

| Record | Late wet | Late dry | Early wet | Early dry | Continuous drift | Half-up drift |
|---|---:|---:|---:|---:|---:|---:|
| A | 20.25 | 20 | 20 | 20 | 1/4 | 0 |
| B | 20.75 | 20.25 | 20 | 20 | 1/2 | 1 |

B has larger squared drift both continuously and after standard rounding. Change only the shared offset u in floor(x+u). From 0 to 1/4 the records tie, from 1/4 to 3/4 B has larger drift, and from 3/4 to 1 B has smaller drift. Each interval includes its lower endpoint and excludes its upper one. The same relative ordering at two chosen settings need not hold throughout.

[Design](Offset.md) · [Exact calculation](threshold.py) · [Independent checks](test_threshold.py) · [Results](test_threshold.txt)

## A bound that does not depend on the grid

Let D(u) be the signed contrast with weights w = (1,−1,−1,1). Each code either stays fixed or increases by one as u traverses [0,1). Between any two offsets at most two positive and two negative jumps can occur. Thus the range of D is at most two codes. Its variance is at most one squared code, since squared distance from the midpoint is at most one. The bound is sharp. With positive entries 20.5 and negative entries 20, the contrast spends equal widths at 0 and 2. A strictly positive continuous contrast of at least one cannot become strictly negative, because the integer maximum would then be at most one and a negative value occupies positive width. The same holds after sign reversal.

The uniform integral of floor(x+u) equals x. The average contrast is therefore the original signed contrast. Write v(t) = frac(t)(1−frac(t)). A difference of two rounded values takes the two neighbouring integers around their real difference, or one integer when exact. Its variance is v of that difference. Since the weights sum to zero, expanding pairwise squared differences gives

    Var D = −Σᵢ<ⱼ wᵢ wⱼ v(xᵢ−xⱼ)
    mean of D² = (continuous drift)² + Var D.

With independent offsets the variance would instead be the sum of v(xᵢ). The shared expression contains the effects of cancellation. It does not explain the location of any particular record at the original offset.

## Enumeration

Across 6,561 ordered records on the quarter-code grid, 489 had zero continuous drift. Of those, 136 had nonzero drift at the half-up threshold and 260 at some threshold. A strict sign reversal occurred in 52 records at half-up and 280 at some threshold. Shared variance was smaller than independent variance in 4,768 records, equal in 921 and larger in 872.

Run `python penalties/test_threshold.py`. The event scan groups simultaneous jumps before comparing records. Direct enumeration checked every boundary and interval midpoint against exact rational arithmetic. The counts describe this constructed grid only. A uniform integral is a sensitivity summary, without a claim about physical noise or the prevalence of reversals among the [164 original pairs](Cancellation.md). The mean identity applies before the nonlinear material function.
