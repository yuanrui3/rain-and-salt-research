# Does winning more often also mean a smaller expected error?

In the [registration study](Results.md) two joint distributions of camera shifts gave the neural material very different chances of winning all four comparisons. A method can win often and still incur larger losses. We ask whether changing the pairing alone can reverse the sign of an **expected difference in mean squared error**, with the same uniform distribution on each axis.

Keep the same synthetic fields, 165 interior sites, common reference translation, scalar roughness and unnormalized normal components at 8 and 12 seconds. Keep all data, predictions, fitted parameters, units and checks unchanged. Read this as a retrospective diagnostic. The joint areas, permutations and pointwise comparisons are known. Publish the design and invented checks before computing any new expected errors on those fields.

## Decisions

Let f(x,y) be neural loss minus table loss, in the original mean squared units for one channel and time. Normalize each allowed shift by 2.5 mm. Report four separate expectations, with negative favouring the network. Use a single law of (X,Y) across all four. No sums across channels.

1. **Primary.** Can any one of the four expected comparisons take both strict signs when the two magnitudes have any dependence but the two signs are independent fair draws, independent of magnitudes? Give exact extrema for each comparison. Report a zero separately. This family has zero covariance between signed shifts.
2. **Secondary.** Allow arbitrary dependence, keeping both signed marginals uniform on [−1,1]. Seek a pair of feasible laws producing opposite strict signs for each comparison. Exclude a reversal only with a bound that rules out one strict sign. Otherwise report unresolved. This bound may be loose.
3. Report all four expected differences under independence, the two magnitude endpoints with fair signs, Y = X, Y = −X, and all eight [published assignments](results.txt) with independent uniform draws inside each chosen rectangle. Include the earlier joint win intervals for the assignments' respective target events. State whether a **single** listed law makes all four expected differences strictly negative or all four strictly positive. Do not combine extrema obtained at different laws.

## Why one mixed moment suffices under fair signs

Put U = |X| and V = |Y|. Each is uniform on [0,1]. In quadrant (s,t), write the interaction coefficient

    d(s,t) = f(s,t) − f(s,0) − f(0,t) + f(0,0).

Bilinear interpolation adds d(s,t) U V to a constant and two one-axis terms. Only the interaction can change expectation. Under fair independent signs its contribution is the average of the four d values times E[UV]. Independence gives 1/4. Nonnegativity of E[(U−V)²] and E[(U+V−1)²] bounds E[UV] between 1/6 and 1/3. Set V = 1−U or V = U to attain those endpoints. Both endpoints apply to all four comparisons simultaneously, with the direction for each depending on its own coefficient.

## A check for all joint laws

Define z(x) = (x, 2|x|−1). Each coordinate has mean zero and variance 1/3 under the uniform marginal. Their covariance is zero by symmetry. Write μ for the independent expectation. After subtracting terms with fixed expectations, the difference from μ is E[z(X)ᵀ M z(Y)], where

    M = sum over s,t of d(s,t) times
        [ st / 4    s / 8 ]
        [ t / 8     1 /16 ].

Indeed U times the indicator of sign s equals (1 + z₂(X) + 2s z₁(X))/4. Expanding both factors leaves exactly the stated mixed terms. A singular value decomposition rotates the two vectors separately. Each rotated component still has variance 1/3. Cauchy–Schwarz bounds the magnitude of each paired expectation by 1/3. Therefore

    (E[f] − μ)² ≤ (sum of the four squared entries of M + 2 |det M|) / 9.

This is the square of the sum of singular values divided by nine. Compare squared rational numbers with μ² before rounding. Equality of the bound and μ² permits a tie and excludes a strict reversal when μ is nonzero. If both vanish every law ties. The bound need not be attainable.

## Verification and limits

* Reproduce the original exact corners, denominator, omission and null controls, area report and permutation checks before using them. Reject incomplete inputs. Stop interpretation on disagreement.
* Verify the independent expectation by direct quadrature on each quadrant. For the four singular laws integrate along each segment using endpoints and midpoint with Simpson weights. For every occupied assignment cell average the four corners and separately evaluate its centre. Compare every result with the mixed-moment expression using exact fractions.
* Check every law against the general bound and every fair-sign example against its exact interval. Require invented constant, additive, signed product, magnitude product, mixed asymmetric, zero endpoint, reversal and inconclusive cases. Preserve ties and all unresolved outcomes.

Even a strict advantage in expected loss here would describe one synthetic effect with specified alignment uncertainty. It cannot identify the camera law, give a perceptual threshold or validate the material in real footage.
