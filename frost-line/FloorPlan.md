# How much absolute tolerance would reconcile the full record?

The [initial comparison](Results.md) found that reported zero spreads forced exact interpolation of noncollinear means. Excluding all those visits allowed a two-endpoint blend at one reported standard deviation. Removing the warm end of a record changes the physical trajectory being tested. Here we keep every visit and ask how much the intervals themselves would need to change. This is retrospective. The original two comparisons and all six files are known. Fix the new tests before computing any new thresholds.

## Three interval rules

For each file separately use all its visits at 450, 550 and 750 nm. Let r denote the reported mean and s the reported standard deviation for one band and visit. Use closed intervals r ± h. The parameter e is a nonnegative absolute tolerance in the reflectance units of the file. Use three rules.

* **Floor** (primary) uses h = max(s, e) throughout.
* **Zeros only** uses h = e when s = 0 and h = s elsewhere. This leaves every positive spread unchanged.
* **Uniform** uses h = e throughout, without any spread information.

Use the same unconstrained affine line and one freely chosen blend fraction per visit as in the [earlier design](Plan.md). Keep all original digests, columns and conditions. Do not clip intervals or estimate a population parameter. For each file and rule find the smallest feasible e in [0,1]. Verify e = 0 fails and e = 1 fits or report an exception. Find adjacent grid points k/2²⁰ and (k+1)/2²⁰ such that the first rejects and the second admits a line. Feasibility is monotone because intervals expand. Report all 18 brackets. The floor must cost no more than either alternative. Count strict separations only if implied by the brackets. Also compare to e = 1/200 and 1/100 as illustrative fixed absolute scales. Neither scale represents an instrument calibration, byte precision or a visibility threshold.

## Independent checks

Use exact rational comparisons. Confirm the upper endpoint by explicit common blend fractions and the lower endpoint by separate elimination of cycle inequalities in every orientation. Recheck both endpoints using reversed row order and an independent interval construction. At the rejected endpoint test all three two-band projections by direct slope bounds as well as the general solver. Report which pairs already reject, including any case where the joint test alone fails. Test that a reported zero left unchanged still rules out the original blend for all six records at one standard deviation.

Use manufactured data with a known nonzero threshold, intervals that just touch, a constant coordinate, mixed signs, and a case where changing only zero spreads cannot repair the fit. Verify containment of each grid bracket by testing both neighboring grid decisions. Check that changing units consistently gives the same decision. Keep all failures and resolve any disagreement before interpreting the result. Preserve the original analysis and every visit. No rendering, training, simulator or holdout data enter this comparison.

Derived checks use [Spadaccia et al. (2023), version 1](https://doi.org/10.5281/zenodo.7681502), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [source limitations](Results.md) still apply. A threshold is the smallest coordinate allowance under a specified rule. It does not estimate actual uncertainty or certify physical linearity.
