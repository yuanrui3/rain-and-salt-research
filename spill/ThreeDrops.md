# A reversal that no pair of knot curves detects

A search over single bends can miss a change in the ordering of two predictors. Even taking every mixture of two knot curves can miss it. Here is a construction with five pairs, four readings per pair and the same mask in both arms. It uses the actual roughness formula from the [concavity protocol](ConcavityPlan.md). The readings are invented. We make no assumption that the trained fits or the storm generator produce them.

![Three slope profiles and their average. The average falls inside a region of negative differences entirely surrounded by positive edges.](drops.svg)

## Five pairs

Use byte codes 0, 63, 126, 189 and 252. Write h for the stored value of 63/255. Even as binary64 numbers these five levels are exactly 0, h, 2h, 3h and 4h. Write sᵢ for the secant slope of g between (i−1)h and ih, and dᵢ = sᵢ − sᵢ₊₁. The slopes decrease weakly from at most 0.66 to at least 0.18.

For a tuple (a,b,c,d), the cells have frost h times the four entries in order early wet, early dry, late wet and late dry. Each cell has roughness 0.09 + m g(f). Late wet minus late dry minus early wet plus early dry cancels the offset. The tuple (i−1,i,j−1,j) gives m h (sᵢ − sⱼ).

| Mask m | First arm | Second arm |
|---:|---|---|
| 1 | (0,0,0,0) | (0,1,1,2) |
| 1 | (0,0,0,0) | (1,2,2,3) |
| 1 | (0,0,0,0) | (2,3,3,4) |
| 5/8 | (0,1,3,4) | (0,0,0,0) |
| 1/8 | (0,0,0,0) | (3,4,0,0) |

Let Δ be the second arm's mean squared contrast minus the first arm's. Summing the five rows gives

    5 Δ / h² = d₁² + d₂² + d₃² − (25/64)(d₁ + d₂ + d₃)² + s₄²/64.

## Why the edges miss the reversal

A bend between knots can change the slope on one interval from the larger to the smaller slope. The secant slope there is a weighted average of the two. At most two adjacent drops can be nonzero. A mixture of two curves bending at knots also has at most two nonzero drops, even if separated. In either case the sum of squares is at least half the square of the sum. Since 25/64 < 1/2, the expression is at least 0.18²/64 = 81/160000. A constant slope of 0.18 attains this bound.

Instead put equal mass on the knot curves at h, 2h and 3h. The successive slopes are 0.66, 0.50, 0.34 and 0.18. Substitution gives **5 Δ / h² = −2031/160000**. In the figure, each drop is 0.48 times its mixing weight. The sign changes where the sum of squared weights equals 25/64 − (0.18/0.48)²/64. This is a circle in the plane of weights summing to one. Its interior is negative. The protocol returns unresolved for this example. The extra three-curve witness explains why a positive edge minimum alone would be misleading.

## Why adding a fixed number of bends cannot solve the general problem

For any positive integer k, take n = 2k + 1 drops on n+1 equal intervals. Use continuous inputs here. Keep the same construction with n rows comparing consecutive slopes, one comparing the first with the last at mask c and one measuring only the final slope at mask b. Choose

    1/n < c² < 1/(n−1),
    0 < b² < (c² − 1/n) (0.48/0.18)²,    b ≤ 1.

Such masks can be rational. Round 1/√n **up strictly** to the next multiple of 1/(16n²) for c. The increase in its square is at most 2/(16n²) + 1/(256n⁴), smaller than the available gap 1/[n(n−1)]. Set b = c² − 1/n. It is positive and below one, so its square satisfies the required inequality.

A piecewise linear law with at most k bends has at most 2k nonzero drops. Its sum of squared drops is at least the square of the total drop divided by n−1. The final slope term makes the comparison strictly positive. Equal drops totaling 0.48 with final slope 0.18 give a strictly negative comparison. This statement allows more pairs and finer inputs as k grows. It gives no lower bound on how many bends the fixed byte experiment needs.

## Checks

Run `python spill/test_three_drops.py` for the five constructed pairs. It compares the four-cell formula to the quadratic form, checks the full single-bend family with the earlier triangle solver, and verifies the edge minimum and the negative witness exactly. It also tests the circle boundary and checks the equal-drop construction for k from 1 through 64 with exact rational masks. Run `python spill/drops_figure.py` to reproduce the diagram. No fitted data are needed.
