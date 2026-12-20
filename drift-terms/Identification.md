# When do the two drift terms have a unique value?

The [storm comparison](Results.md) used two sensitivity rules and gave the same qualitative decision with both. What does that agreement establish? For a single pair of histories, **the two terms are fixed by the discrete gradient conditions exactly when the two shifts are collinear**. The total is always fixed. Here we consider the continuous two-coordinate input before coverage and a differentiable map with continuous gradient.

## Existing methods

The sensitivity vectors are discrete gradients. [Ehrhardt et al., §2, p. 6](https://arxiv.org/pdf/1805.06444#page=6) give the mean value and Itoh–Abe coordinate increment formulas. Our segment rule uses the former. Our axis rule averages the latter over both coordinate orders. Multiplying the straight-path sensitivities by the respective coordinate changes also gives the integrated gradients attribution of [Sundararajan, Taly and Yan, §3](https://proceedings.mlr.press/v70/sundararajan17a/sundararajan17a.pdf#page=3). We use these established constructions to compare two histories. We make no priority claim for the integration or attribution rules.

## A single-pair result

For a scalar map f, let G(p,q) be continuous, symmetric on exchanging its two arguments, equal to the ordinary gradient at p = q, and satisfy

    G(p,q) · (q − p) = f(q) − f(p).

Let a and b be the two shifts from early to late predictions, g and h their respective discrete gradients under one common rule, and

    C = (g + h) · (a − b) / 2
    S = (g − h) · (a + b) / 2.

Their sum is g · a − h · b. If a and b are collinear and nonzero, each is a known multiple of the other. Therefore g · b and h · a are fixed by the two observed changes as well. If one shift vanishes, its gradient is fixed by the diagonal condition and the other cross product vanishes. Both terms are thus independent of the rule in every collinear case.

Conversely let J rotate a vector counterclockwise by 90 degrees. For any fixed vector k define another rule on the entire domain by adding

    (k · d) Jd,   d = q − p

to G(p,q). This correction is continuous, unchanged when d changes sign, zero on the diagonal and perpendicular to d. It preserves every scalar change. Expanding C shows that the correction changes it by

    −det(a,b) k · (a + b) / 2.

The change in S has the opposite sign. If the shifts are independent then a + b is nonzero. Taking k to be any scalar multiple of a + b permits any desired change in C for this pair. Once chosen, the same k applies to both histories and every other input.

## What the result leaves open

The proof permits general discrete gradients. The modified rule need not be a path average, respect partial derivative bounds or satisfy additional attribution axioms. This construction does not show that one common rule can produce any desired allocation over a whole collection of pairs. We did not use it to change the two rules or decisions in the storm study. Collinearity concerns the physical shifts and is separate from whether a scalar frost change is zero.

[Monotone paths](../path-bounds/Plan.md) give finite bounds instead. An exact two-history example shows why the restriction still allows a sign change in one term.

The [exact check](ambiguity.py) uses the frost polynomial on the unit square. It enumerates the nine states with both coordinates in {0, 1/2, 1} and every ordered quadruple. The correction with k = a + b preserves each scalar change. C remains fixed for all 2,289 collinear cases and changes in all 4,272 independent cases. These are constructed cases without weather data. Run `python -B drift-terms/ambiguity.py` from the repository root.
