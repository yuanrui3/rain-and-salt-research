# Does a diminishing roughness slope protect the eight-bit ranking?

## Question and scope

In the [single-bend comparison](HingeResults.md), the higher-weight fit had greater schedule drift on eight-bit frost for every allowed law whose slope stayed constant or decreased once. Continuous frost admitted a reversal. The byte result leaves a gap. A response can flatten many times, or smoothly, and an ordering of squared errors need not survive averaging several responses.

Test **every increasing concave law with secant slopes between 0.18 and 0.66**, at the stored byte inputs. The primary hypothesis is that the higher-weight fit has strictly greater mean squared drift throughout this class on all 164 previously inspected pairs. Repeat omitting pair index 30 from scoring alone. Publish this plan before forming the new cross terms. No new samples, tuning, selection of folds or inspection of reserved groups. The result concerns synthetic roughness drift across two schedules. It does not rank physical accuracy, visibility or the fitted neural material.

## A finite simplex for the entire class

At each site use roughness 0.09 + m g(f), with fixed reference mask m, stored frost f and g(0) = 0. Fix the law at that site across storms, schedules, histories and predictors. Retain the two numerical paths and identity checks in [the input reconstruction](ranking_inputs.py). For each comparison sort the distinct scored frost values across arms and add 0 and 1. Write these knots as t₀ through tₙ. Use the exact binary values from each reconstruction, including ties.

At the knots every permissible law is a convex mixture of

    bᵢ(f) = 0.18 f + 0.48 min(f, tᵢ),    i = 0,…,n.

Indeed let sⱼ be the secant slope on interval j, numbered 1 through n. Assign mass (0.66 − s₁)/0.48 at zero, (sⱼ − sⱼ₊₁)/0.48 at each interior knot and (sₙ − 0.18)/0.48 at one. These masses are nonnegative and sum to one. On interval j the mixture slope is 0.18 plus 0.48 times the mass at knots j through n, exactly sⱼ. Conversely every mixture gives an admissible piecewise linear curve. This proof concerns the values at the sampled knots. It imposes no interpolation choice between them on the original law.

## What would settle the comparison?

For each fit construct D with one row per storm pair and one column per basis curve. Each entry is late wet minus late dry minus early wet plus early dry applied to m bᵢ(f). The common offset cancels. With N pairs, form

    K = (D_bothᵀ D_both − D_mainᵀ D_main) / N.

A vector of masses w gives the difference wᵀ K w in mean squared drift. The site inputs are shared. Strict positivity for all mixtures at one site suffices for any collection of such site laws. A nonpositive witness may be repeated at every site. This is a strict copositivity question. Checking the diagonal alone misses interactions between different bends.

Use the following fixed tests, with rational arithmetic for every decision.

1. Record the smallest matrix entry L and its indices i ≤ j. Since the products wᵢ wⱼ sum to one, L is a lower bound. If L > 0 the strict ordering holds.
2. Find the smallest attained value U over every pair of knots including repeats, with mass x at i and 1−x at j. Check endpoints and any strictly interior minimum of this univariate quadratic. Ties use lexicographically smallest (i,j,x). For L break ties by (i,j). U ≤ 0 refutes strict increase. A negative value and a positive diagonal establish a reversal.
3. If L ≤ 0 < U, try a second certificate. Set A to K with positive off-diagonals replaced by zero. Starting from a vector of ones d, check whether A d is strictly positive componentwise. If all diagonal entries are positive, also check up to 32 simultaneous updates dᵢ ← (1 + Σⱼ≠ᵢ |Aᵢⱼ| dⱼ) / Aᵢᵢ, rescaling K beforehand by its largest absolute entry for these updates only. Use the first passing vector. Then diag(d) A diag(d) is symmetric, strictly diagonally dominant with positive diagonal, so A is positive definite. K − A is entrywise nonnegative. If neither test settles the sign, report unresolved. Do not interpret a negative matrix entry alone as a reversal.

Report N, knot count, L, U, their indices and knot values, x, both RMS values at U, the sign decision and which certificate passed on each input path. Report the first passing iteration and minᵢ (A d)ᵢ/dᵢ in original units if using step 3. Keep ties and unresolved cases. These bounds need not be the global minimum.

## Independent verification

Recompute every entry from the untransformed cells using a second construction of the basis and independent summation. Check all adjacent edges against the earlier single-bend ordering, including both constant slopes. Replay the minimizing mixture directly in the four cells, including mask and offset, and require exact agreement of the mean squared difference. Check the same witnesses on both arithmetic paths with absolute RMS tolerance 10⁻¹². A discrepancy in classification or a failed check blocks a robust claim. Verify synthetic examples with a negative cross term but strict positivity, an interior reversal, a tie, and positive edges with a negative interior mixture. Use invented inputs only for these preliminary controls.

## Why both bounds matter

Here are two invented matrices, unrelated to the storm values. With rows (1,−2) and (−2,9) the entry bound is negative, yet the form is (x−2y)² + 5y² and is strictly positive on the simplex. For the opposite failure, take a three-by-three matrix with diagonal 3 and all other entries −2. Every edge has minimum 1/2. Equal mass on all three vertices gives −1/3. Thus an exhaustive search over pairs of bends can miss a reversal. Both cases are included in [the synthetic controls](test_concavity.py).

Run `python spill/test_concavity.py` for the basis, two ways of constructing the matrix, exact edge checks and the sign controls. The [first construction](concavity.py) evaluates each storm response on an integer grid and accumulates signed outer products. The [second](concavity_audit.py) first counts weighted ordered pairs of frost levels and integrates the piecewise constant derivative in each knot coordinate. Neither control reads the fitted inputs.
