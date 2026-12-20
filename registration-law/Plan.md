# Can separate calibration of horizontal and vertical shifts predict a joint win?

The [shared translation comparison](../shared-shift/Results.md) measured area. Reading that area as a probability assumes a distribution of registration errors. Suppose we know the entire distribution of each offset separately. We still need to know how horizontal and vertical errors occur together.

**Primary question.** With uniform horizontal and vertical offsets, can dependence alone move the probability of the neural material winning all four comparisons by at least ten percentage points from the independent case? Use the same question for the fitted table as a secondary outcome. Ten points is a reporting threshold for this sensitivity check. It has no perceptual interpretation.

This is retrospective. The original maps, joint areas and zero-shift decisions are known. Publish this design and the invented examples before computing any new bounds on those maps.

## Three error models

Every trial draws one reference translation, shared between methods, stamped and unstamped branches, sites, times and channels. In units of 2.5 mm, let X and Y each be uniform on [−1,1]. Compare three nested families.

1. Independent X and Y. This recovers the earlier area calculation.
2. Uniform magnitudes with arbitrary dependence between them. Choose the signs independently of each other and of the magnitudes by fair coin flips. This makes the offsets uncorrelated. It is only one class of uncorrelated errors.
3. Any dependence with the stated marginals, including distributions supported on curves.

Use the [same 165 interior sites, interpolation and squared errors](../shift/Plan.md), taking neural minus table on roughness and on normal vectors at 8 and 12 seconds. A neural win requires **all four** differences strictly negative. A table win requires all four strictly positive. Include ties and mixed decisions in the denominator. Use a single draw for all four decisions. Report extrema separately for each event. Their optimizing distributions need not be the same. The outcome is a probability of a strict joint win, distinct from which material has smaller mean loss.

## Calculation

Partition each positive half-axis into n equal bins and reflect them across zero. Use n = 64 and 128, with 128 primary. Do not tune the grid after seeing results. A vertical or horizontal bin boundary has zero mass under every permitted law because each marginal is continuous. A diagonal need not have zero mass.

In each open cell use the four exact integer corner signs of each bilinear field. For a strict positive sign the lower indicator requires all four values nonnegative and at least one positive. The upper indicator requires at least one positive value. Negate the field to test negative signs. Multiply the four lower indicators together and the four upper indicators together. Interior bilinear weights are positive, making both bounds valid even under singular dependence. An upper indicator of one can be inconclusive because different fields might be positive in disjoint parts of the cell.

For the unrestricted family use the resulting 2n by 2n indicator matrices. For the fair-sign family work on the n by n magnitude grid, adding the four reflected cell values and dividing by four. Independence averages all cells equally. We use the step-function assignment result of [Hofer and Iacò, Theorem 2.1](https://arxiv.org/pdf/1401.1602#page=5). For an m by m grid, multiplying the cell masses by m gives a doubly stochastic matrix. Each permutation is feasible by drawing the first bin uniformly, taking its paired second bin and sampling uniformly inside the rectangle. For the fair-sign case draw signs afterwards.

Compute the smallest and largest sums for each indicator matrix by integer assignment, taking the complement for maxima. Divide by m and, for the summed signs, by four. The two minima enclose the infimum of the event probability. The two maxima enclose its supremum. Require every selected permutation to attain a certified bound from row and column potentials whose sums do not exceed any corresponding cost. These bounds hold for fractional tables as well. A certificate applies to the step function. We do not assume a continuous optimum is attained or that the interval width vanishes at higher resolution.

## Decisions and controls

Use the archived depth-12 independent bounds for the baseline. If its interval is [a,b], and the infimum and supremum are enclosed by [l,L] and [u,U], the supremum of the absolute change lies between max(0,a−L,u−b) and max(0,b−l,U−a). A lower bound of at least 0.10 certifies a change of that size via a feasible permutation. An upper bound below 0.10 excludes it. Otherwise report unresolved. Never turn an unresolved band into an estimated probability. Report the two signed directions separately too.

* Recover the nine original field samples per channel and time by the two existing exact constructions. Reproduce each earlier independent area enclosure at the original depth. Require the area intervals at both new resolutions to contain it.
* Independently count the lower and upper cells for both strict joint events with the earlier vertical sweep. Check the ordering of the three families for each envelope and nesting on refinement. Retain the two active contact-versus-omission controls across the whole square and the null ties at 2, 14 and 16 seconds.
* Use [synthetic checks](test_law.py) for the [assignment solver](assignment.py) and [cell arithmetic](cells.py). Verify agreement with exhaustive permutations on small matrices, reject bad certificates and retain a diagonal case where bounds need not close. Stop interpretation on any disagreement.

No camera errors were measured. The synthetic result cannot establish likely field accuracy, perceptual superiority, natural ice behaviour or a need for a learned material.
